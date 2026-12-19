#!/usr/bin/env python3
"""Universal Colab A100 Setup for Elmo_Heresy_Groza Az_H3 v1.5 (Drive-first + full public HF fallback).

Works identically on any A100 Pro account (whether Google Drive has ComfyUI_Colab/models or not).
Installs ComfyUI v0.48.2 + all Az_H3 v1.5 custom nodes + unpacks /content/elmo_v15_refs.zip + verifies all 7 models.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

COMFY_DIR = Path("/content/ComfyUI")
COMFY_REPO = "https://github.com/Comfy-Org/ComfyUI.git"
COMFY_COMMIT = os.environ.get("COMFY_COMMIT", "d17e3b67206f516a278a7b4b22bd312cdb0ec2ca")

DRIVE_MODELS_DIR = Path("/content/drive_models")
PROTECTED_PKG_PREFIXES = (
    "torch",
    "torchvision",
    "torchaudio",
    "numpy",
    "triton-windows",
    "onnxruntime-directml",
)

REQUIRED_GIT_NODES = [
    ("ComfyUI-ximiao-H3-Toolbox", "https://github.com/AraneaQwQ/ComfyUI-ximiao-H3-Toolbox.git"),
    ("ComfyUI-H3-HeadGroupQKV", "https://github.com/Bartimaeous777/ComfyUI-H3-HeadGroupQKV.git"),
    ("ComfyUI-KJNodes", "https://github.com/kijai/ComfyUI-KJNodes.git"),
    ("rgthree-comfy", "https://github.com/rgthree/rgthree-comfy.git"),
    ("ComfyUI-VideoHelperSuite", "https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git"),
    ("ComfyUI-Easy-Use", "https://github.com/yolain/ComfyUI-Easy-Use.git"),
    ("ComfyUI-ReservedVRAM", "https://github.com/Windecay/ComfyUI-ReservedVRAM.git"),
    ("ComfyUI-FeiHou-Toolbox", "https://github.com/FX-FeiHou/ComfyUI-FeiHou-Toolbox.git"),
]


def run(cmd: list[str], cwd: Path | None = None, check: bool = True, env: dict | None = None) -> int:
    print(f"[RUN] {' '.join(cmd)}", flush=True)
    res = subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=env)
    if check and res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}")
    return res.returncode


def filter_requirements(req_path: Path) -> list[str]:
    lines: list[str] = []
    for raw in req_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("-i ") or line.startswith("--"):
            continue
        pkg = re.split(r"[<>=!~\[\s;]", line, maxsplit=1)[0].lower()
        if any(pkg == p or pkg.startswith(p + "-") for p in PROTECTED_PKG_PREFIXES):
            continue
        lines.append(line)
    return lines


def unpack_refs() -> None:
    zp = Path("/content/elmo_v15_refs.zip")
    dst = Path("/content/elmo_v15_refs")
    if zp.is_file():
        dst.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zp, "r") as zf:
            zf.extractall(dst)
        print(f"[REFS] Extracted {len(list(dst.iterdir()))} files into {dst}", flush=True)


def install_comfyui() -> None:
    print(f"=== [1/4] ComfyUI v0.48.2 ({COMFY_COMMIT[:10]}) ===", flush=True)
    run(["nvidia-smi", "--query-gpu=name,compute_cap,memory.total,memory.free", "--format=csv"], check=False)
    run(["df", "-h", "/content"], check=False)
    if not (COMFY_DIR / ".git").is_dir():
        run(["git", "clone", COMFY_REPO, str(COMFY_DIR)])
    else:
        run(["git", "-C", str(COMFY_DIR), "fetch", "--tags", "origin"], check=False)
    run(["git", "-C", str(COMFY_DIR), "checkout", COMFY_COMMIT])
    pkgs = filter_requirements(COMFY_DIR / "requirements.txt") + [
        "huggingface_hub", "hf_transfer", "av", "safetensors>=0.4.2",
        "scenedetect>=0.6.4,<0.8", "imageio-ffmpeg", "opencv-python-headless",
    ]
    pkgs = list(dict.fromkeys(pkgs))
    rc = run([sys.executable, "-m", "pip", "install", "-q", "--prefer-binary", *pkgs], check=False)
    if rc != 0:
        for p in pkgs:
            run([sys.executable, "-m", "pip", "install", "-q", "--prefer-binary", p], check=False)


def install_custom_nodes() -> None:
    print("=== [2/4] Az_H3 v1.5 Custom Nodes ===", flush=True)
    cn_dir = COMFY_DIR / "custom_nodes"
    cn_dir.mkdir(parents=True, exist_ok=True)
    for dup in ("ComfyUI-ximiao-H3-Toolbox-main", "ComfyUI-H3-ClipStream", "H3-Long-Video-Manager"):
        if (cn_dir / dup).exists():
            shutil.rmtree(cn_dir / dup, ignore_errors=True)
    extra_reqs: list[str] = []
    for name, url in REQUIRED_GIT_NODES:
        dst = cn_dir / name
        if not dst.is_dir():
            run(["git", "clone", "--depth", "1", url, str(dst)], check=False)
        else:
            run(["git", "-C", str(dst), "pull", "--ff-only"], check=False)
        req = dst / "requirements.txt"
        if req.is_file():
            extra_reqs.extend(filter_requirements(req))
    extra_reqs = list(dict.fromkeys(extra_reqs))
    if extra_reqs:
        rc = run([sys.executable, "-m", "pip", "install", "-q", "--prefer-binary", *extra_reqs], check=False)
        if rc != 0:
            for p in extra_reqs:
                run([sys.executable, "-m", "pip", "install", "-q", "--prefer-binary", p], check=False)


def link_drive_models() -> None:
    print("=== [3/4] Drive-First Model Link ===", flush=True)
    if not DRIVE_MODELS_DIR.is_dir():
        print("[INFO] No /content/drive_models present; will fetch all models directly from HF.", flush=True)
        return
    comfy_models = COMFY_DIR / "models"
    linked = 0
    for src in sorted(DRIVE_MODELS_DIR.rglob("*.safetensors")):
        rel = src.relative_to(DRIVE_MODELS_DIR)
        dst = comfy_models / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.is_symlink() or dst.exists():
            dst.unlink()
        dst.symlink_to(src)
        print(f"  [DRIVE-LINK] {rel} ({src.stat().st_size/1e9:.2f} GB)", flush=True)
        linked += 1
    print(f"[OK] Linked {linked} Drive model(s).", flush=True)


def ensure_models_hf() -> None:
    print("=== [4/4] Ensure All 7 Az_H3 v1.5 Models (HF Fallback) ===", flush=True)
    os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "1"
    from huggingface_hub import HfApi, hf_hub_download

    api = HfApi()
    models_root = COMFY_DIR / "models"

    def has_any(cat_dir: Path, patterns: list[str]) -> Path | None:
        if not cat_dir.is_dir():
            return None
        for f in cat_dir.rglob("*.safetensors"):
            if f.exists() and f.stat().st_size > 1024 * 1024:
                for pat in patterns:
                    if all(tok.lower() in f.name.lower() for tok in pat.split("*")):
                        return f
        return None

    def ensure_one(label: str, dst_dir: Path, check_patterns: list[str], repos: list[str], prefer_patterns: list[str]):
        hit = has_any(dst_dir, check_patterns)
        if hit:
            print(f"[CACHE-HIT] {label}: {hit} ({hit.stat().st_size/1e9:.2f} GB)", flush=True)
            return hit
        dst_dir.mkdir(parents=True, exist_ok=True)
        for rid in repos:
            try:
                files = [f for f in api.list_repo_files(rid) if f.endswith(".safetensors")]
            except Exception as e:
                print(f"[WARN] list_repo_files({rid}) failed: {e}", flush=True)
                continue
            chosen = None
            for pat in prefer_patterns:
                for f in files:
                    if all(tok.lower() in f.lower() for tok in pat.split("*")):
                        chosen = f
                        break
                if chosen:
                    break
            if not chosen and files:
                chosen = files[0]
            if not chosen:
                continue
            dst = dst_dir / Path(chosen).name
            print(f"[HF-DL] {label}: {rid} :: {chosen} -> {dst}", flush=True)
            cached = Path(hf_hub_download(repo_id=rid, filename=chosen))
            if dst.is_symlink() or dst.exists():
                dst.unlink()
            dst.symlink_to(cached.resolve())
            print(f"[OK] {label}: {dst.name} ({cached.stat().st_size/1e9:.2f} GB)", flush=True)
            return dst
        raise RuntimeError(f"Failed to acquire {label} from {repos}")

    ensure_one(
        "UNet PRISM_int8",
        models_root / "diffusion_models" / "minimax",
        ["PRISM_int8", "dasiwaHybridV2_int8"],
        ["OliviaRossi/Minimax-h3_Singularity-x-10Eros-Max_PRISM"],
        ["PRISM_int8"],
    )
    ensure_one(
        "CLIP Qwen3-VL 32B",
        models_root / "text_encoders",
        ["qwen3vl_32b*minimax_h3"],
        ["Comfy-Org/MiniMax-H3"],
        ["qwen3vl_32b_minimax_h3_nvfp4_awq", "qwen3vl_32b_minimax_h3_int8", "qwen3vl_32b"],
    )
    ensure_one(
        "Video VAE",
        models_root / "vae",
        ["minimax_h3_video_vae"],
        ["Comfy-Org/MiniMax-H3"],
        ["minimax_h3_video_vae_mt_fp16", "minimax_h3_video_vae_fp16", "minimax_h3_video_vae"],
    )
    ensure_one(
        "Audio VAE",
        models_root / "vae",
        ["minimax_h3_audio_vae"],
        ["Comfy-Org/MiniMax-H3"],
        ["minimax_h3_audio_vae_fp32", "minimax_h3_audio_vae"],
    )
    ensure_one(
        "Turbo V4 LoRA",
        models_root / "loras",
        ["turbo_v4*step600"],
        ["drbaph/MiniMax-H3-Turbo-Lora-ComfyUI", "larryvrh/MiniMax-H3-Turbo-Lora", "Comfy-Org/MiniMax-H3"],
        ["turbo_v4*step600*ema*comfyui", "turbo_v4*step600*comfyui", "turbo_v4*step600", "turbo_v4"],
    )
    ensure_one(
        "3D Latent Upscaler",
        models_root / "latent_upscale_models",
        ["latent_upscaler_3d"],
        ["LBH-123-AI/Minimax_h3_latent_Upscaler", "Asirus/Minimax-H3-Latent-Upscaler-BF16-MAXQUALITY", "Comfy-Org/MiniMax-H3"],
        ["3d*conv*bf16", "3d*bf16", "3d*fp16", "upscaler"],
    )
    ensure_one(
        "TAEH3 Approx",
        models_root / "vae_approx",
        ["taeh3"],
        ["t8star/Taeh3-Comfy"],
        ["taeh3"],
    )
    print("=== ELMO A100 V1.5 SETUP COMPLETE ===", flush=True)


def main() -> None:
    unpack_refs()
    install_comfyui()
    install_custom_nodes()
    link_drive_models()
    ensure_models_hf()


if __name__ == "__main__":
    main()
