# MiniMax H3 v1.5 提示词范例与三轨写法速查

本目录收录了在 Colab A100 v1.5 上实战验证通过的 5 份完整 **MiniMax H3 官方 6-Section（六段式）** 提示词范例，以及可直接修改路径运行的 `example_jobs_queue.json`。

## 核心三轨写法速查

| 模式 | 任务前缀 (`summary`) | 关键写法 | 适用场景 | 范例文件 |
| --- | --- | --- | --- | --- |
| **Track A · 纯 Ref2VA 自由运镜** | `[reference generation]` | 用 `<Picture 1..N>` 锁角色四视图/武器，用外部光影帧作 `attribute_transfer` | 大场面拉远、自由运镜、避免原片像素污染 | `01_TrackA_Ref2VA_GF2_Finale.txt`<br>`02_TrackA_Ref2VA_NightOrdnance.txt` |
| **Track B · 1:1 原片骨架直接换皮** | `[video editing + reference generation]` | 必须以 `The target video is an edited version of <Video 1>.` 开头，且 `retention_analysis` 标 `<Video 1>: fully_preserved` | 严格复刻电影/CG 运镜、剪辑点与动作骨架的 1:1 换皮 | `03_TrackB_VideoEdit_1to1_BridgeReskin.txt`<br>`04_TrackB_VideoEdit_1to1_MechSweep.txt` |
| **原生 `<Audio 1>` 音色参考与口型同步** | `[reference generation + audio reference]` | 喂入 5–8 秒干净干声 WAV 到 `ref_audios`，正文写 `<Subject 1> (S1) ... <d>[Japanese] 台词</d>` | 角色克隆原配音色 + 精准日/中/英文口型同步 | `05_AudioRef_JP_VoiceClone.txt` |

## 搭配使用的 Skills
- **官方六段式结构规范**：`skills/h3-prompt-writing/SKILL.md` & `references/ref-en.txt`
- **少前 2 高精 NPR+PBR 混合渲染**：`skills/GF2/MiniMaxH3-GFL2-Character-Images-SKILL.md`
- **干净二次元三渲二质感**：`skills/干净的三渲二风格skill！！！/` & `skills/h3-realtime-toon-cgi/`
