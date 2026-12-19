#!/usr/bin/env python3
"""Colab A100/L4 Step 2: Az_H3 v1.5 Dual-Pass + Motion Context V2 Continuation Headless Batch Runner.

Upgraded to match: v1.5版本—【阿喵喵优化】阿喵喵的全新双采接续工作流 1.5 显存速度全方面优化.json

Key v1.5 upgrades over v1:
  1. ComfyUI v0.48.2+ native ModelAttentionBackend ('comfy kitchen attention' on CU130, auto-fallback on CU128).
  2. Independent Pass 1 & Pass 2 model branches with VRAM-auto-tuned MiniMaxH3HeadGroupQKV (exact Note 2 table)
     replacing legacy MiniMaxLowVRAMAttention + MiniMaxChunkFeedForward.
  3. Independent Pass 1 & Pass 2 BlockSparseAttention: defaults to Spark-Attn (keep 20% / 25%, dense_blocks='0-2,49')
     for higher subtle-detail fidelity; supports SPARSE_MODE=spark|spark_hq|sol|sol_hq|off.
  4. Single Qwen3-VL 32B encoding via MiniMaxH3ReferenceToVideo (Pass 1) + zero-cost EmptyMiniMaxH3LatentAV (Pass 2),
     cutting text/vision conditioning time & peak RAM in HALF.
  5. Faster v1.5 dual-pass sigmas: first_steps=5, second_steps=3, extra_steps=1, start_at_sigma=0.7 (cosine).
  6. Native Motion Context V2 seamless continuation (continue_from: null | 'latest' | '<prev_shot_id>'),
     with Masked Hold + Pass-2 PreparedHoldV2 + Pass-2 OverlapRestoreV2 (enabled=True on Pass 2, False on Pass 1)
     via headless-compatible AmiaomiaoH3_MiniMaxClipPickerV2 / AmiaomiaoH3_MiniMaxClipSaverV2.
  7. Optional per-shot ASMR LoRA (asmr.safetensors) + optional Pass-1/Pass-2 LoRA chaining.
"""
from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

COMFY_DIR = Path("/content/ComfyUI")
JOBS_JSON = Path(os.environ.get("ASMR_JOBS_JSON", "/content/kar98k_pilot_jobs.json"))
SERVER = "http://127.0.0.1:8188"

BASE_REQUIRED_NODES = [
    "UNETLoader",
    "CLIPLoader",
    "VAELoader",
    "LoraLoaderModelOnly",
    "LatentUpscaleModelLoader",
    "MiniMaxH3SigmaShift",
    "MiniMaxH3ReferenceToVideo",
    "EmptyMiniMaxH3LatentAV",
    "AmiaomiaoH3_TwoPassSigmas",
    "AmiaomiaoH3_SecondPassPrepare",
    "AmiaomiaoH3_ReleaseTextEncoder",
    "BasicGuider",
    "RandomNoise",
    "KSamplerSelect",
    "SamplerCustomAdvanced",
    "VAEDecode",
    "VAEDecodeAudio",
    "LoadImage",
    "VHS_VideoCombine",
]


def get_mem_telemetry() -> str:
    try:
        mem = subprocess.check_output(["free", "-m"], text=True).splitlines()[1].split()
        ram_str = f"RAM={mem[2]}/{mem[1]}MiB"
    except Exception:
        ram_str = "RAM=?"
    try:
        gpu = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total", "--format=csv,noheader"],
            text=True,
        ).strip()
        gpu_str = f"GPU=({gpu})"
    except Exception:
        gpu_str = "GPU=?"
    return f"{ram_str} {gpu_str}"


def http_json(url: str, payload: dict | None = None, timeout: int = 30) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8").strip()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {e.code} on {url}: {body[:1500]}") from e


def get_gpu_vram_cc_cuda() -> tuple[float, float, float]:
    vram_gb, cc, cuda_ver = 0.0, 8.0, 12.8
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.total,compute_cap", "--format=csv,noheader,nounits"],
            text=True,
        ).strip()
        parts = [p.strip() for p in out.splitlines()[0].split(",")]
        vram_gb = float(parts[0]) / 1024.0
        cc = float(parts[1])
    except Exception:
        pass
    try:
        import torch
        if torch.version.cuda:
            cparts = torch.version.cuda.split(".")
            cuda_ver = float(f"{cparts[0]}.{cparts[1]}")
    except Exception:
        pass
    return vram_gb, cc, cuda_ver


def headgroup_qkv_profile(vram_gb: float, is_pass2: bool) -> dict:
    """Auto-select HeadGroupQKV settings from v1.5 Note 2 VRAM table."""
    if vram_gb >= 70.0:  # A100 80GB / H100
        return {
            "head_groups": 1,
            "block_input": "keep (stock)",
            "chunk_feed_forward": True,
            "chunk_tokens": 65536,
            "verify": False,
            "final_layer": "chunked norm (bit-exact)" if is_pass2 else "stock",
            "tuning": "manual",
        }
    if vram_gb >= 36.0:  # A100 40GB / L40S 48GB
        return {
            "head_groups": 2,
            "block_input": "keep (stock)",
            "chunk_feed_forward": True,
            "chunk_tokens": 16384,
            "verify": False,
            "final_layer": "chunked norm (bit-exact)",
            "tuning": "manual",
        }
    if vram_gb >= 20.0:  # L4 24GB / RTX 3090/4090
        return {
            "head_groups": 7 if is_pass2 else 4,
            "block_input": "release early",
            "chunk_feed_forward": True,
            "chunk_tokens": 8192,
            "verify": False,
            "final_layer": "chunked norm (bit-exact)",
            "tuning": "manual",
        }
    if vram_gb >= 14.0:  # 16GB
        return {
            "head_groups": 7,
            "block_input": "recompute (lowest VRAM)" if is_pass2 else "release early",
            "chunk_feed_forward": True,
            "chunk_tokens": 4096 if is_pass2 else 8192,
            "verify": False,
            "final_layer": "chunked norm (bit-exact)",
            "tuning": "manual",
        }
    # <= 12GB (v1.5 public default)
    return {
        "head_groups": 14 if is_pass2 else 7,
        "block_input": "recompute (lowest VRAM)",
        "chunk_feed_forward": True,
        "chunk_tokens": 4096,
        "verify": False,
        "final_layer": "chunked norm (bit-exact)",
        "tuning": "manual",
    }


def stage_assets(refs_dir: Path) -> None:
    dst_dir = COMFY_DIR / "input"
    dst_dir.mkdir(parents=True, exist_ok=True)
    copied = 0
    if refs_dir.is_dir():
        for fp in sorted(refs_dir.iterdir()):
            if fp.is_file():
                shutil.copy2(fp, dst_dir / f"asmrv2_{fp.name}")
                copied += 1
    print(f"[INPUT] Staged {copied} ref images into {dst_dir}", flush=True)

    # Link optional LoRAs from /content/loras/ into ComfyUI/models/loras/
    extra_lora_dir = Path("/content/loras")
    if extra_lora_dir.is_dir():
        for src in sorted(extra_lora_dir.glob("*.safetensors")):
            dst = COMFY_DIR / "models" / "loras" / src.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.is_symlink() or dst.exists():
                dst.unlink()
            dst.symlink_to(src.resolve())
            print(f"[LORA] Linked {src} -> {dst} ({src.stat().st_size/1e6:.1f} MB)", flush=True)


def start_comfyui(vram_gb: float, cc: float) -> subprocess.Popen | None:
    try:
        stats = http_json(f"{SERVER}/system_stats", timeout=3)
        print(f"[COMFY] Already running: version={stats.get('system', {}).get('comfyui_version')}", flush=True)
        return None
    except Exception:
        pass

    cmd = [
        sys.executable,
        str(COMFY_DIR / "main.py"),
        "--listen", "127.0.0.1",
        "--port", "8188",
        "--disable-auto-launch",
    ]
    if cc < 8.0:
        cmd.append("--force-fp16")
    if vram_gb >= 70.0:
        cmd.append("--highvram")
    else:
        cmd.extend(["--reserve-vram", "1.5"])
    print(f"[COMFY] Launching v1.5 stack (VRAM={vram_gb:.1f} GiB, CC={cc:.1f}): {' '.join(cmd)}", flush=True)
    log_path = Path("/content/comfyui_h3_v15.log")
    log_fh = log_path.open("w", encoding="utf-8")
    proc = subprocess.Popen(cmd, cwd=str(COMFY_DIR), stdout=log_fh, stderr=subprocess.STDOUT, start_new_session=True)

    for i in range(180):
        if proc.poll() is not None:
            log_fh.close()
            tail = log_path.read_text(encoding="utf-8", errors="ignore")[-4000:]
            raise RuntimeError(f"ComfyUI exited early (rc={proc.returncode}):\n{tail}")
        try:
            stats = http_json(f"{SERVER}/system_stats", timeout=3)
            print(f"[COMFY] Ready in {i}s | ver={stats.get('system', {}).get('comfyui_version')} | devs={stats.get('devices', [])}", flush=True)
            return proc
        except Exception:
            time.sleep(1)
    proc.terminate()
    raise TimeoutError("ComfyUI startup timeout")


def resolve_choice(obj_info: dict, node: str, field: str, candidates: list[str], optional: bool = False) -> str | None:
    if node not in obj_info:
        if optional:
            return None
        raise RuntimeError(f"Node {node} missing in /object_info")
    inp = obj_info[node].get("input", {})
    spec = inp.get("required", {}).get(field) or inp.get("optional", {}).get(field)
    if not spec or not isinstance(spec, list):
        return candidates[0] if candidates else None
    choices = spec[0]
    if isinstance(choices, list):
        for cand in candidates:
            if not cand:
                continue
            for c in choices:
                if Path(str(c).replace("\\", "/")).name == cand or str(c) == cand:
                    return str(c)
        if optional:
            return None
        raise RuntimeError(f"None of {candidates} found in {node}.{field}: {choices[:20]}")
    return candidates[0] if candidates else None


def inspect_capabilities(obj_info: dict, asmr_lora_name: str, cuda_ver: float) -> dict:
    missing = [n for n in BASE_REQUIRED_NODES if n not in obj_info]
    if missing:
        raise RuntimeError(f"Missing required ComfyUI v0.48.2 / Az_H3 v1.5 nodes: {missing}")

    models: dict[str, str | None] = {
        "unet": resolve_choice(obj_info, "UNETLoader", "unet_name", [
            "Minimax-h3_Singularity_x_10Eros-Max_PRISM_int8.safetensors",
            "DasiwaMinimaxH3_dasiwaHybridV2_int8.safetensors",
        ]),
        "clip": resolve_choice(obj_info, "CLIPLoader", "clip_name", [
            "qwen3vl_32b_heretic_minimax_h3_nvfp4.safetensors",
            "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
            "qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
        ]),
        "video_vae": resolve_choice(obj_info, "VAELoader", "vae_name", [
            "minimax_h3_video_vae_mt_fp16.safetensors",
            "minimax_h3_video_vae_fp16.safetensors",
            "minimax_h3_video_vae_int8_convrot.safetensors",
        ]),
        "audio_vae": resolve_choice(obj_info, "VAELoader", "vae_name", [
            "minimax_h3_audio_vae_fp32.safetensors",
        ]),
        "turbo_lora": resolve_choice(obj_info, "LoraLoaderModelOnly", "lora_name", [
            "minimax_h3_turbo_v4_step600_ema_comfyui_B.safetensors",
            "minimax_h3_turbo_v4_step600_ema_pruned_comfyui.safetensors",
            "minimax_h3_turbo_v4_step600_pruned_comfyui.safetensors",
            "minimax_h3_turbo_v4_step600_ema.safetensors",
        ]),
        "upscaler": resolve_choice(obj_info, "LatentUpscaleModelLoader", "model_name", [
            "minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors",
            "minimax_h3_latent_upscaler_3d_bf16.safetensors",
            "minimax_h3_latent_upscaler_3d_fp16.safetensors",
        ]),
        "asmr_lora": resolve_choice(obj_info, "LoraLoaderModelOnly", "lora_name", [asmr_lora_name], optional=True) if asmr_lora_name else None,
    }

    # Check attention backend & sparse attention schema dynamically
    attn_backend_node = "ModelAttentionBackend" if "ModelAttentionBackend" in obj_info else None
    attn_backend_field = None
    attn_backend_choice = None
    if attn_backend_node:
        req = obj_info[attn_backend_node].get("input", {}).get("required", {})
        for k, v in req.items():
            if k != "model" and isinstance(v, list) and isinstance(v[0], list):
                attn_backend_field = k
                choices = v[0]
                pref = os.environ.get("ATTN_BACKEND", "comfy kitchen attention" if cuda_ver >= 13.0 else "pytorch")
                for c in choices:
                    if str(c).lower() == pref.lower():
                        attn_backend_choice = str(c)
                        break
                if not attn_backend_choice:
                    for c in choices:
                        if ("kitchen" in str(c).lower() and cuda_ver >= 13.0) or ("pytorch" in str(c).lower() and cuda_ver < 13.0):
                            attn_backend_choice = str(c)
                            break
                break

    has_headgroup = "MiniMaxH3HeadGroupQKV" in obj_info
    has_sparse = "BlockSparseAttention" in obj_info
    sparse_req = obj_info.get("BlockSparseAttention", {}).get("input", {}).get("required", {}) if has_sparse else {}
    has_motion_v2 = all(
        n in obj_info
        for n in (
            "AmiaomiaoH3_MiniMaxClipPickerV2",
            "AmiaomiaoH3_MiniMaxClipSaverV2",
            "AmiaomiaoH3_MiniMaxH3MotionContextClipStreamV2",
            "AmiaomiaoH3_MiniMaxH3MotionContextPreparedHoldV2",
            "AmiaomiaoH3_MiniMaxH3OverlapRestoreClipStreamV2",
            "AmiaomiaoH3_MiniMaxH3MotionContextTrimClipStreamV2",
        )
    )
    trim_node = (
        "AmiaomiaoH3_MiniMaxH3MotionContextTrimClipStreamV2"
        if "AmiaomiaoH3_MiniMaxH3MotionContextTrimClipStreamV2" in obj_info
        else "AmiaomiaoH3_MiniMaxH3MotionContextTrimClipStream"
    )

    caps = {
        "models": models,
        "attn_backend_node": attn_backend_node,
        "attn_backend_field": attn_backend_field,
        "attn_backend_choice": attn_backend_choice,
        "has_headgroup": has_headgroup,
        "has_sparse": has_sparse,
        "sparse_keys": list(sparse_req.keys()),
        "has_motion_v2": has_motion_v2,
        "trim_node": trim_node,
        "cuda_ver": cuda_ver,
    }
    print(f"[CHECK] v1.5 Capabilities: {json.dumps(caps, ensure_ascii=False)}", flush=True)
    return caps


def build_sparse_inputs(model_src: list, mode: str, is_pass2: bool, sparse_keys: list[str]) -> dict | None:
    """Build BlockSparseAttention inputs matching v1.5 Note 3 & Note 6176."""
    mode = (mode or "spark").strip().lower()
    if mode in ("off", "none", "false", "0"):
        return None

    start_p = 0.0 if is_pass2 else 0.2
    end_p = 1.0
    dense_blocks = "0-2,49"  # v0.48+ does NOT support '-1'

    if mode in ("spark", "spark_hq"):
        keep_pct = (40 if is_pass2 else 30) if mode == "spark_hq" else (25 if is_pass2 else 20)
        inp = {
            "model": model_src,
            "selection": "spark-attn",
            "start_percent": start_p,
            "end_percent": end_p,
            "dense_blocks": dense_blocks,
            "min_tokens": 12288,
            "extra_tokens": 0,
            "sink_conditioning": "exact_kv_and_rows",
            "verbose": False,
        }
        inp["selection.keep_percent"] = keep_pct
        return inp

    # SOL-Attn
    tau = (1.0 if is_pass2 else 1.1) if mode == "sol_hq" else 1.2
    inp = {
        "model": model_src,
        "selection": "sol-attn",
        "start_percent": start_p,
        "end_percent": end_p,
        "dense_blocks": dense_blocks,
        "min_tokens": 12288,
        "extra_tokens": 256,
        "sink_conditioning": "exact_kv_and_rows",
        "verbose": False,
    }
    inp["selection.tau"] = tau
    return inp


def build_v15_workflow(
    shot_id: str,
    prompt_text: str,
    ref_images: list[str],
    ref_videos: list[str],
    ref_audios: list[str] | None,
    caps: dict,
    vram_gb: float,
    seed: int,
    pass1_w: int,
    pass1_h: int,
    pass2_w: int,
    pass2_h: int,
    length: int,
    trim_cap: int,
    asmr_strength: float,
    first_steps: int,
    second_steps: int,
    extra_steps: int,
    sparse_mode: str,
    ref_image_size: str,
    release_clip: bool,
    project_name: str,
    continue_from: str | None,
    context_length: str,
    enable_audio_context: bool,
    audio_context_length: int,
    save_to_clipbin: bool,
) -> dict:
    models = caps["models"]
    wf: dict[str, dict] = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": models["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": models["clip"], "type": "minimax", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": models["video_vae"]}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": models["audio_vae"]}},
        "5": {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {"model": ["1", 0], "lora_name": models["turbo_lora"], "strength_model": 1.0},
        },
        "6": {"class_type": "LatentUpscaleModelLoader", "inputs": {"model_name": models["upscaler"]}},
    }

    base_model = ["5", 0]
    if models.get("asmr_lora") and asmr_strength > 0:
        wf["5b"] = {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {"model": base_model, "lora_name": models["asmr_lora"], "strength_model": float(asmr_strength)},
        }
        base_model = ["5b", 0]

    # Sigma Shift (Video=12.0, Audio=3.0)
    wf["7"] = {"class_type": "MiniMaxH3SigmaShift", "inputs": {"model": base_model, "shift_video": 12.0, "shift_audio": 3.0}}
    attn_base = ["7", 0]

    # v1.5 ModelAttentionBackend (comfy kitchen attention on CU130)
    if caps.get("attn_backend_node") and caps.get("attn_backend_field") and caps.get("attn_backend_choice"):
        wf["8"] = {
            "class_type": caps["attn_backend_node"],
            "inputs": {"model": attn_base, caps["attn_backend_field"]: caps["attn_backend_choice"]},
        }
        attn_base = ["8", 0]

    # Independent Pass 1 & Pass 2 model branches (v1.5 HeadGroupQKV + Sparse Attention)
    use_sparse = caps["has_sparse"] and caps["cuda_ver"] >= 13.0 and sparse_mode not in ("off", "none")

    if caps["has_headgroup"]:
        p1_hg = headgroup_qkv_profile(vram_gb, is_pass2=False)
        p2_hg = headgroup_qkv_profile(vram_gb, is_pass2=True)
        wf["11"] = {"class_type": "MiniMaxH3HeadGroupQKV", "inputs": {"model": attn_base, **p1_hg}}
        wf["12"] = {"class_type": "MiniMaxH3HeadGroupQKV", "inputs": {"model": attn_base, **p2_hg}}
        p1_model = ["11", 0]
        p2_model = ["12", 0]
    else:
        wf["11"] = {"class_type": "MiniMaxLowVRAMAttention", "inputs": {"model": attn_base, "head_chunks": 4}}
        wf["11b"] = {"class_type": "MiniMaxChunkFeedForward", "inputs": {"model": ["11", 0], "chunks": 2, "seq_threshold": 4096}}
        p1_model = ["11b", 0]
        p2_model = ["11b", 0]

    if use_sparse:
        sp1 = build_sparse_inputs(p1_model, sparse_mode, is_pass2=False, sparse_keys=caps["sparse_keys"])
        sp2 = build_sparse_inputs(p2_model, sparse_mode, is_pass2=True, sparse_keys=caps["sparse_keys"])
        if sp1:
            wf["13"] = {"class_type": "BlockSparseAttention", "inputs": sp1}
            p1_model = ["13", 0]
        if sp2:
            wf["14"] = {"class_type": "BlockSparseAttention", "inputs": sp2}
            p2_model = ["14", 0]

    # v1.5 Two-Pass Sigmas (default 5 + 3 + 1 cosine)
    wf["15"] = {
        "class_type": "AmiaomiaoH3_TwoPassSigmas",
        "inputs": {
            "model": p1_model,
            "scheduler": "simple",
            "first_steps": int(first_steps),
            "second_steps": int(second_steps),
            "extra_steps": int(extra_steps),
            "start_at_sigma": 0.7,
            "end_at_sigma": 0.0,
            "spacing": "cosine",
        },
    }

    # Reference Images + Optional Reference Videos -> SINGLE MiniMaxH3ReferenceToVideo encoding (v1.5 2x faster conditioning!)
    ref_inputs: dict[str, list] = {}
    for idx, fn in enumerate(ref_images):
        nid = str(20 + idx)
        wf[nid] = {"class_type": "LoadImage", "inputs": {"image": f"asmrv2_{fn}"}}
        ref_inputs[f"ref_images.ref_image_{idx}"] = [nid, 0]

    for idx, vfn in enumerate(ref_videos or []):
        vnid = str(26 + idx)
        wf[vnid] = {
            "class_type": "VHS_LoadVideo",
            "inputs": {
                "video": f"asmrv2_{vfn}",
                "force_rate": 24,
                "custom_width": 0,
                "custom_height": 0,
                "frame_load_cap": 0,
                "skip_first_frames": 0,
                "select_every_nth": 1,
            },
        }
        ref_inputs[f"ref_videos.ref_video_{idx}"] = [vnid, 0]

    for idx, afn in enumerate(ref_audios or []):
        anid = str(28 + idx)
        wf[anid] = {"class_type": "LoadAudio", "inputs": {"audio": f"asmrv2_{afn}"}}
        ref_inputs[f"ref_audios.ref_audio_{idx}"] = [anid, 0]

    wf["30"] = {
        "class_type": "MiniMaxH3ReferenceToVideo",
        "inputs": {
            "clip": ["2", 0],
            "vae": ["3", 0],
            "audio_vae": ["4", 0],
            "prompt": prompt_text,
            "width": pass1_w,
            "height": pass1_h,
            "length": length,
            "ref_image_size": ref_image_size,
            **ref_inputs,
        },
    }
    # Zero-cost Pass-2 empty AV template latent (v1.5)
    wf["40"] = {
        "class_type": "EmptyMiniMaxH3LatentAV",
        "inputs": {"width": pass2_w, "height": pass2_h, "length": length},
    }

    use_clipbin = caps["has_motion_v2"] and (bool(continue_from) or save_to_clipbin)
    if use_clipbin:
        picker_mode = "接续前段" if continue_from else "全新段落"
        clip_sel = continue_from if continue_from else "latest"
        wf["60"] = {
            "class_type": "AmiaomiaoH3_MiniMaxClipPickerV2",
            "inputs": {
                "project_name": project_name,
                "mode": picker_mode,
                "clip_selection": clip_sel,
                "passes": "双采",
                "context_length": str(context_length),
                "enable_audio_context": bool(enable_audio_context),
                "audio_context_length": int(audio_context_length),
            },
        }
        # Pass 1 Motion Context V2 (defer_hold=False, masked hold)
        wf["61"] = {
            "class_type": "AmiaomiaoH3_MiniMaxH3MotionContextClipStreamV2",
            "inputs": {
                "conditioning": ["30", 0],
                "vae": ["3", 0],
                "latent": ["30", 1],
                "context_latent": ["60", 0],
                "audio_vae": ["4", 0],
                "link": ["60", 2],
                "context_length": str(context_length),
                "audio_context_length": int(audio_context_length),
                "enable_audio_context": bool(enable_audio_context),
                "defer_hold": False,
                "hold_mode": "masked",
                "geiru_drop": "off",
            },
        }
        p1_cond = ["61", 0]
        p1_latent = ["61", 2]

        # Pass 2 Motion Context V2 (defer_hold=True, masked hold)
        wf["62"] = {
            "class_type": "AmiaomiaoH3_MiniMaxH3MotionContextClipStreamV2",
            "inputs": {
                "conditioning": ["30", 0],
                "vae": ["3", 0],
                "latent": ["40", 0],
                "context_latent": ["60", 1],
                "audio_vae": ["4", 0],
                "link": ["60", 2],
                "context_length": str(context_length),
                "audio_context_length": int(audio_context_length),
                "enable_audio_context": bool(enable_audio_context),
                "defer_hold": True,
                "hold_mode": "masked",
                "geiru_drop": "off",
            },
        }
        p2_cond_raw = ["62", 0]
        p2_template = ["62", 2]
        p2_trim_frames = ["62", 1]
        p2_tail_drop = ["62", 3]
    else:
        p1_cond = ["30", 0]
        p1_latent = ["30", 1]
        p2_cond_raw = ["30", 0]
        p2_template = ["40", 0]
        p2_trim_frames = 0
        p2_tail_drop = 0

    # Release Text Encoder before Pass 1/2 sampling (configurable; avoids RAM OOM on <=40GB)
    wf["39"] = {
        "class_type": "AmiaomiaoH3_ReleaseTextEncoder",
        "inputs": {"pass_through": p1_latent, "clip": ["2", 0], "enabled": bool(release_clip)},
    }

    # Pass 1 Sampling
    wf["31"] = {"class_type": "BasicGuider", "inputs": {"model": p1_model, "conditioning": p1_cond}}
    wf["32"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": int(seed)}}
    wf["33"] = {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}}
    wf["34"] = {
        "class_type": "SamplerCustomAdvanced",
        "inputs": {"noise": ["32", 0], "guider": ["31", 0], "sampler": ["33", 0], "sigmas": ["15", 0], "latent_image": ["39", 0]},
    }

    # Pass 1 Overlap Restore (disabled per v1.5 Note 34)
    p1_out_latent = ["34", 1]
    if use_clipbin:
        wf["63"] = {
            "class_type": "AmiaomiaoH3_MiniMaxH3OverlapRestoreClipStreamV2",
            "inputs": {
                "samples": ["34", 1],
                "trim_frames": ["61", 1],
                "context_latent": ["61", 4],
                "link": ["60", 2],
                "enabled": False,
            },
        }
        p1_out_latent = ["63", 0]

    # Second Pass Prepare (3D Latent Upscaler -> Pass 2 resolution)
    wf["41"] = {
        "class_type": "AmiaomiaoH3_SecondPassPrepare",
        "inputs": {
            "upscale_model": ["6", 0],
            "first_pass": p1_out_latent,
            "template": p2_template,
            "positive": p2_cond_raw,
            "audio_policy": "auto",
            "second_pass_audio_source": "legacy_policy",
            "second_pass_audio_strength": 0.0,
            "keep_video_refs": True,
        },
    }

    # Pass 2 Prepared Hold V2 (Masked Hold lock after upscale, per v1.5 graph node 6155)
    p2_in_latent = ["41", 0]
    if use_clipbin:
        wf["64"] = {
            "class_type": "AmiaomiaoH3_MiniMaxH3MotionContextPreparedHoldV2",
            "inputs": {
                "latent": ["41", 0],
                "link": ["60", 2],
                "trim_frames": ["62", 1],
                "context_latent": ["60", 1],
            },
        }
        p2_in_latent = ["64", 0]

    # Pass 2 Sampling
    wf["42"] = {"class_type": "BasicGuider", "inputs": {"model": p2_model, "conditioning": ["41", 1]}}
    wf["43"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": int(seed) + 1000}}
    wf["44"] = {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}}
    wf["45"] = {
        "class_type": "SamplerCustomAdvanced",
        "inputs": {"noise": ["43", 0], "guider": ["42", 0], "sampler": ["44", 0], "sigmas": ["15", 1], "latent_image": p2_in_latent},
    }

    # Pass 2 Overlap Restore (enabled=True per v1.5 Note 34)
    p2_final_latent = ["45", 0]
    if use_clipbin:
        wf["65"] = {
            "class_type": "AmiaomiaoH3_MiniMaxH3OverlapRestoreClipStreamV2",
            "inputs": {
                "samples": ["45", 0],
                "trim_frames": ["62", 1],
                "context_latent": ["62", 4],
                "link": ["60", 2],
                "enabled": True,
            },
        }
        p2_final_latent = ["65", 0]

    # Decode Video + Audio
    wf["50"] = {"class_type": "VAEDecode", "inputs": {"samples": p2_final_latent, "vae": ["3", 0]}}
    wf["51"] = {"class_type": "VAEDecodeAudio", "inputs": {"samples": p2_final_latent, "vae": ["4", 0]}}

    trim_inputs = {
        "images": ["50", 0],
        "audio": ["51", 0],
        "trim_frames": p2_trim_frames,
        "fps": 24.0,
        "match_tail": True,
        "frames_cap": trim_cap,
    }
    if caps["trim_node"].endswith("V2"):
        trim_inputs["tail_drop"] = p2_tail_drop
    wf["52"] = {"class_type": caps["trim_node"], "inputs": trim_inputs}

    wf["53"] = {
        "class_type": "VHS_VideoCombine",
        "inputs": {
            "images": ["52", 0],
            "audio": ["52", 1],
            "frame_rate": 24,
            "loop_count": 0,
            "filename_prefix": f"h3_v15/{shot_id}",
            "format": "video/h264-mp4",
            "pix_fmt": "yuv420p",
            "crf": 17,
            "save_metadata": True,
            "trim_to_audio": False,
            "pingpong": False,
            "save_output": True,
        },
    }

    if use_clipbin and save_to_clipbin:
        wf["66"] = {
            "class_type": "AmiaomiaoH3_MiniMaxClipSaverV2",
            "inputs": {
                "link": ["60", 2],
                "latent_1": p1_out_latent,
                "latent_2": p2_final_latent,
                "video": ["53", 0],
                "prompt": prompt_text,
                "shot_tag": "Auto",
            },
        }

    return wf


def submit_and_wait(wf: dict, shot_id: str) -> dict:
    res = http_json(f"{SERVER}/prompt", payload={"prompt": wf}, timeout=60)
    pid = res["prompt_id"]
    print(f"[RUN] {shot_id}: queued prompt_id={pid}", flush=True)
    t0 = time.time()
    last_log = 0.0
    while True:
        hist = http_json(f"{SERVER}/history/{pid}", timeout=30)
        if pid in hist:
            entry = hist[pid]
            st = entry.get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI error on {shot_id}: {json.dumps(st.get('messages', []), ensure_ascii=False)[:1500]}")
            print(f"[DONE] {shot_id} finished in {time.time()-t0:.1f}s | {get_mem_telemetry()}", flush=True)
            return entry
        elapsed = time.time() - t0
        if elapsed - last_log >= 25.0:
            print(f"  [WAIT] {shot_id}: {elapsed:.0f}s | {get_mem_telemetry()}", flush=True)
            last_log = elapsed
        time.sleep(3)


def make_preview_sheet(mp4_path: Path, out_jpg: Path) -> None:
    import cv2
    import numpy as np

    cap = cv2.VideoCapture(str(mp4_path))
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 192
    picks = [0, n_frames // 4, n_frames // 2, (3 * n_frames) // 4, max(0, n_frames - 2)]
    tiles = []
    for fi in picks:
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, frame = cap.read()
        if not ok:
            continue
        frame = cv2.resize(frame, (384, 216), interpolation=cv2.INTER_AREA)
        cv2.putText(frame, f"f{fi} ({fi/24.0:.1f}s)", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 240, 200), 1, cv2.LINE_AA)
        tiles.append(frame)
    cap.release()
    if tiles:
        sheet = np.hstack(tiles)
        cv2.imwrite(str(out_jpg), sheet, [int(cv2.IMWRITE_JPEG_QUALITY), 88])


def main() -> None:
    cfg = json.loads(JOBS_JSON.read_text(encoding="utf-8"))
    refs_dir = Path(cfg["refs_dir"])
    out_dir = Path(cfg["out_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    vram_gb, cc, cuda_ver = get_gpu_vram_cc_cuda()
    print(f"[ENV] VRAM={vram_gb:.1f} GiB | CC={cc:.1f} | PyTorch CUDA={cuda_ver}", flush=True)

    stage_assets(refs_dir)
    proc = start_comfyui(vram_gb, cc)
    try:
        obj_info = http_json(f"{SERVER}/object_info", timeout=30)
        caps = inspect_capabilities(obj_info, cfg.get("asmr_lora_name", ""), cuda_ver)

        filt_raw = os.environ.get("SHOT_FILTER", "").strip()
        filt = {x.strip() for x in filt_raw.split(",") if x.strip()} if filt_raw else None

        sparse_mode_default = os.environ.get("SPARSE_MODE", cfg.get("sparse_mode", "spark"))
        ref_image_size_default = os.environ.get("REF_IMAGE_SIZE", cfg.get("ref_image_size", "max"))
        release_clip_env = os.environ.get("RELEASE_CLIP", "").strip().lower()
        if release_clip_env in ("1", "true", "yes"):
            release_clip_default = True
        elif release_clip_env in ("0", "false", "no"):
            release_clip_default = False
        else:
            release_clip_default = bool(cfg.get("release_clip", vram_gb < 70.0))

        project_name = cfg.get("project_name", "Kar98k_LapPillow_v15")
        clip_id_map: dict[str, str] = {}

        for shot in cfg["shots"]:
            sid = shot["shot_id"]
            if filt and sid not in filt:
                continue
            final_mp4 = out_dir / f"{sid}.mp4"
            if final_mp4.exists() and final_mp4.stat().st_size > 200 * 1024:
                print(f"[SKIP] Already exists: {final_mp4.name}", flush=True)
                continue

            cont_raw = shot.get("continue_from")
            cont_target = clip_id_map.get(cont_raw, cont_raw) if cont_raw else None
            save_bin = bool(shot.get("save_to_clipbin", cfg.get("save_to_clipbin", False))) or any(
                s.get("continue_from") in (sid, "latest") for s in cfg["shots"]
            )

            wf = build_v15_workflow(
                shot_id=sid,
                prompt_text=shot["prompt"],
                ref_images=shot["refs"],
                ref_videos=shot.get("ref_videos", []),
                ref_audios=shot.get("ref_audios", []),
                caps=caps,
                vram_gb=vram_gb,
                seed=int(shot["seed"]),
                pass1_w=int(shot.get("pass1_w", cfg.get("pass1_w", 864))),
                pass1_h=int(shot.get("pass1_h", cfg.get("pass1_h", 480))),
                pass2_w=int(shot.get("pass2_w", cfg.get("pass2_w", 1280))),
                pass2_h=int(shot.get("pass2_h", cfg.get("pass2_h", 704))),
                length=int(shot.get("length", cfg.get("length", 192))),
                trim_cap=int(shot.get("trim_cap", cfg.get("trim_cap", 192))),
                asmr_strength=float(shot.get("asmr_lora_strength", cfg.get("asmr_lora_strength", 0.0))),
                first_steps=int(shot.get("first_steps", cfg.get("first_steps", 5))),
                second_steps=int(shot.get("second_steps", cfg.get("second_steps", 3))),
                extra_steps=int(shot.get("extra_steps", cfg.get("extra_steps", 1))),
                sparse_mode=str(shot.get("sparse_mode", sparse_mode_default)),
                ref_image_size=str(shot.get("ref_image_size", ref_image_size_default)),
                release_clip=bool(shot.get("release_clip", release_clip_default)),
                project_name=project_name,
                continue_from=cont_target,
                context_length=str(shot.get("context_length", cfg.get("context_length", "22"))),
                enable_audio_context=bool(shot.get("enable_audio_context", cfg.get("enable_audio_context", False))),
                audio_context_length=int(shot.get("audio_context_length", cfg.get("audio_context_length", 24))),
                save_to_clipbin=save_bin,
            )
            entry = submit_and_wait(wf, sid)

            # Capture clip_id if saved via MiniMaxClipSaverV2
            saver_out = entry.get("outputs", {}).get("66", {})
            if isinstance(saver_out, dict):
                for vals in saver_out.values():
                    if isinstance(vals, list) and vals and isinstance(vals[0], str):
                        clip_id_map[sid] = vals[0]
                        print(f"[CLIPBIN] Saved {sid} -> clip_id={vals[0]}", flush=True)
                        break

            # Locate saved mp4 from VHS_VideoCombine output
            saved_mp4 = None
            for nout in entry.get("outputs", {}).values():
                if not isinstance(nout, dict):
                    continue
                for item in (nout.get("gifs") or []) + (nout.get("videos") or []):
                    fn = item.get("filename", "")
                    if fn.endswith(".mp4"):
                        cand = COMFY_DIR / "output" / item.get("subfolder", "") / fn
                        if cand.is_file():
                            saved_mp4 = cand
                            break
            if not saved_mp4:
                cands = sorted((COMFY_DIR / "output").rglob(f"*{sid}*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
                if cands:
                    saved_mp4 = cands[0]
            if not saved_mp4:
                raise FileNotFoundError(f"Could not find output MP4 for {sid}")
            shutil.copy2(saved_mp4, final_mp4)
            make_preview_sheet(final_mp4, out_dir / f"{sid}_preview.jpg")
            print(f"[SAVED] {final_mp4.name} ({final_mp4.stat().st_size/1024:.1f} KB)", flush=True)

            # Free transient cache between clips without discarding weights
            try:
                http_json(f"{SERVER}/free", payload={"unload_models": False, "free_memory": True}, timeout=20)
            except Exception:
                pass

        print("=== AZ_H3 V1.5 BATCH COMPLETE ===", flush=True)
    finally:
        if proc and proc.poll() is None:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            except Exception:
                proc.terminate()


if __name__ == "__main__":
    main()
