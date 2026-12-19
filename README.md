# MiniMax H3 v1.5 云端 A100 工作流、提示词与全套 Skills 分享包

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ZyfNO2/MiniMax-H3-A100-v1.5-Workflow-Skills/blob/main/notebooks/MiniMax_H3_v15_A100_OneClick.ipynb)

一套在 **Google Colab A100（40GB / 80GB）** 上实战跑通的 **ComfyUI v0.48.2 + MiniMax H3 v1.5 双采优化工作流** 与 **全套提示词 / Agent Skills 合集**，支持：
- **双采加速 + 低显存优化**：`PRISM_int8` UNet + `Qwen3-VL 32B` + `HeadGroupQKV` + `Spark-Attn` + `Turbo V4` + 3D Latent Upscaler（Pass1 `896×384` 5 步 → Pass2 `1280×544` 3+1 步，A100 上 5 秒 24fps 视频仅需约 **87 秒**！）
- **全模态参考输入**：
  - **Track A (`Ref2VA`)**：多图 `<Picture 1..N>`（角色四视图 + 武器 + 光影构图参考帧）自由运镜出片
  - **Track B (`1:1 Video Edit` 直接换皮)**：官方 `[video editing + reference generation]` + `The target video is an edited version of <Video 1>.` 锁死外部实拍/CG 原片运镜与骨架直接换皮替换主体
  - **原生 `<Audio 1>` 音色参考与口型同步**：喂入 5–8 秒干声 WAV，原生克隆角色声线并驱动精准多语种口型
  - **Motion Context V2 无缝接续**：支持长镜头连贯接续

---

## 一、一键在 Google Colab A100 上运行

点击上方按钮或直接打开链接：  
👉 **[点击一键在 Google Colab 打开 A100 v1.5 笔记本](https://colab.research.google.com/github/ZyfNO2/MiniMax-H3-A100-v1.5-Workflow-Skills/blob/main/notebooks/MiniMax_H3_v15_A100_OneClick.ipynb)**

在 Colab 中选择 **A100 GPU**，依次点运行 **Cell 1 → Cell 2**（自动安装 ComfyUI v0.48.2、8 个必需自定义节点并从 HuggingFace 高速直拉全部 7 个模型），然后任选：
- **Cell 3A（网页交互模式）**：自动生成 Cloudflare Tunnel 公网链接，进入 ComfyUI 网页端左侧 `Workflows` 直接载入 `阿喵喵Az_H3双采接续工作流_分享版.json` 拖图出片；
- **Cell 3B（无头批量出片模式）**：按 `prompts_examples/example_jobs_queue.json` 写好任务队列，一键无人值守全自动批量跑片。

---

## 二、仓库目录一览

| 目录 | 内容说明 |
| --- | --- |
| `notebooks/` | `MiniMax_H3_v15_A100_OneClick.ipynb` — Colab A100/L4/H100 一键启动笔记本 |
| `colab_v15_scripts/` | `colab_a100_setup_v15.py`（环境与模型安装）、`colab_h3_v15_batch_runner.py`（v1.5 双采+音视频参考无头批量引擎）、`models_manifest.json`、`custom_nodes_manifest.json` |
| `workflows_comfyui/` | ComfyUI 可直接导入的 `.json` 工作流（阿喵喵 Az_H3 双采接续工作流、P-H3 图像生成/四视图工作流、视频裁切合并工作流） |
| `prompts_examples/` | 实战跑通的 Track A（Ref2VA）、Track B（1:1 原片换皮）、`<Audio 1>` 日配音色克隆 5 份 6-Section 提示词范例与 `example_jobs_queue.json` |
| `skills/` | 全套 MiniMax H3 提示词与画风 Skills（详见下表） |

---

## 三、收录的全套 Skills（对应本地 `G:\Comfyui\skills` + 官方 H3 规范）

1. **`skills/GF2/`**（少前 2 专项高精 NPR+PBR 混合渲染系列）：
   - `MiniMaxH3-GFL2-Character-Images-SKILL.md` — 少前 2 角色图片/四视图质感规范
   - `MiniMaxH3-GFL2-Action-Transfer-SKILL.md` — 少前 2 动作迁移规范
   - `MiniMaxH3-GFL2-Character-Prep-Full-Workflow-SKILL.md` — 角色筹备全流程
   - `MiniMaxH3-GFL2-First-Person-Shorts-V3-SKILL.md` — 第一人称短片 V3
2. **`skills/干净的三渲二风格skill！！！/` & `skills/h3-realtime-toon-cgi/`**：
   - 二次元游戏实机三渲二（实时 3D + 卡通成组阴影 + 统一场景光照）完整技能、使用方法与案例提示词
3. **`skills/h3-prompt-writing/`**：
   - MiniMax H3 官方六段式（`subject_definitions` / `summary` / `retention_analysis` / `detailed_description` / `overall_soundscape` / `non_diegetic_music`）参考编写规范（含 `ref-en.txt`、`base-en.txt`）
4. **`skills/xiyun-h3/`**：
   - 熙云制 H3 系列（单人/双人角色替换、`character swap` 版、鸣潮渲染风格短片/四视图、动画漫剧全流程、`H3 少前 Pbr NPR 混合渲染 by C酱.zip`）
5. **`skills/ref2va-h3-video-optimizer/`**：
   - 5 套模块化 Ref2VA 风格优化提示词（official / cinematic / portrait / action / landscape）
6. **`skills/cursor-dressup/`**：
   - 鼠标控制人物换装与装饰生成多段 H3 提示词技能（v1 轻量版）

> 注：原本地目录中的大型素材包 `AI剧情工作流所需资源.zip`（约 488 MB）因超过 GitHub 单文件 100 MB 限制未纳入本仓库；其余所有脚本、工作流 JSON、提示词与 Skills 均已完整收录。

---

## 四、A100 v1.5 自动拉取的 7 个核心模型清单

`colab_a100_setup_v15.py` 会自动从 HuggingFace 公开仓库拉取以下 7 个模型（若 Google Drive 缓存目录存在同名文件则优先软链接，零重复下载）：
1. **UNet**: `Minimax-h3_Singularity_x_10Eros-Max_PRISM_int8.safetensors` (~20.3 GB)
2. **Text Encoder**: `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (~15.7 GB)
3. **Video VAE**: `minimax_h3_video_vae_fp16.safetensors` (~5.2 GB)
4. **Audio VAE**: `minimax_h3_audio_vae_fp32.safetensors` (~0.61 GB)
5. **Turbo LoRA**: `minimax_h3_turbo_v4_step600_ema_pruned_comfyui.safetensors` (~0.62 GB)
6. **3D Latent Upscaler**: `minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors` (~0.69 GB)
7. **Preview TAE**: `taeh3.safetensors` (~20 MB)
