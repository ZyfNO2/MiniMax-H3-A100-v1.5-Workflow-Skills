---
name: minimax-h3-gfl2-action-transfer
description: 为 MiniMax H3 Ref2VA（适配 v2.5 万物皆可接续工作流与 Character Swap LoRA）编写通用的视频动作迁移、角色替换与局部道具替换提示词。严格遵循 MiniMax 官方六段式 Ref2VA 规范与《少女前线2：追放》NPR + PBR 动态混合渲染规范，覆盖 24fps 17n+5 帧格对齐、同装潜空间接续与跨装重叠窗转场、分时间轴镜头控制、多主体动态组合、参考图防元素泄露与默认镜头玻璃清洁规则。
---

# MiniMax H3 视频动作迁移与角色替换通用 Skill（少前2 NPR + PBR 混合渲染版）

本 Skill 用于将任意参考视频 `<Video 1>` 的镜头运动、人物表演、景深移焦与环境光影，按段迁移至目标角色参考图 `<Picture 1>`，输出符合 **MiniMax H3 官方 Ref2VA 六段式结构** 与 **《少女前线2：追放》高精度 3D 写实二次元（`NPR + PBR`）动态渲染规范** 的英文视频生成提示词。

---

## 一、通用分段与帧格硬约束（`24fps` + `17n + 5`）

在 `24fps` 采样下，单段参考视频的帧数与时长必须严格对齐 **`17n + 5`** 离散帧格，并保持单一连续镜头（不得跨硬切镜、黑屏或片头片尾演职员表/品牌标志混切）：

| 档位 (`n`) | 合法帧数 (`17n + 5`) | `24fps` 精确时长 | 提示词填写时长 | 12GB 显存通用定位 |
|---|---|---|---|---|
| `n = 1` | **22 帧** | `0.917s` | `0.92s` | 极短瞬切镜头，或 `H3 ClipStream` 尾帧潜空间参考窗口 |
| `n = 2` | **39 帧** | `1.625s` | `1.63s` | **【推荐】** 短促运镜、单次转头、跨装转场前导短段 |
| `n = 3` | **56 帧** | `2.333s` | `2.33s` | **【推荐】** 中短动作段、单次拉镜或定格揭示 |
| `n = 4` | **73 帧** | `3.042s` | `3.04s` | **【主力】** 含虚实焦点转移（Rack Focus）或完整起落幅的标准单镜 |
| `n = 5` | **90 帧** | `3.750s` | `3.75s` | **【稳态上限】** 含转头、位移推进与前景配角穿行的复合长单镜 |
| `n = 6` | **107 帧** | `4.458s` | `4.46s` | 12GB 显存极限档，仅在单一慢速连续动作时谨慎使用；单段不超 107 帧 |

- **防末帧静帧僵死**：切分源视频 `<Video 1>` 时，切片时长应尽量卡准上述 `17n + 5` 对应秒数，避免工作流补帧节点（`5902`）自动复制末帧补齐造成片尾静止僵死画面。

---

## 二、段间衔接通用双模式（同装接续 vs 跨装重叠窗转场）

规划连续多段（前段 → 后段）时，先根据两段之间**是否发生服装/造型替换或剧烈环境跳变**选择衔接模式：

1. **模式 A：同服装/同场景连续段（潜空间接续）**
   - **适用条件**：前后两段为同一角色造型、同一连续环境的顺接镜头。
   - **执行策略**：使用 `H3 ClipStream` 的 **`22` 帧尾帧潜空间接续**（`Auto` / `Strict Chaining`）；源视频切片首尾无缝顺接，后段起幅承接前段落幅姿态与受光状态。
2. **模式 B：跨服装/跨造型或强转场段（独立出片 + 后期转场重叠窗）**
   - **适用条件**：前后两段发生角色服装/皮肤替换或剧烈光影场景切换。
   - **执行策略**：**严禁使用 22 帧潜空间接续**（防止前段服装材质与光影残影串入后段造成串服）；前后两段均必须采用 **`Force Initial` 独立出片**，并在源视频切片时间戳上预留 **`0.40–0.70s`（10–16 帧）动作重叠窗**。两段在重叠时间窗内保持一致的机位、朝向与身体姿态，留给后期剪辑软件做动态模糊或叠化转场；同时在两段提示词中显式排斥对方段落的服装与造型特征。

---

## 三、多主体动态定义与保留关系（Ref2VA 标准槽位）

根据当段镜头的实际元素按需编号定义（未涉及的可选主体不创建空标签，后续编号自动顺延）：

| 角色槽位 | Retention 标记 | 通用定义与约束规则 |
|---|---|---|
| **目标替换角色** `<Subject 1>` | `fully_preserved` | 由 `<Picture 1>` 定义脸型、瞳色、发型、发饰、服装材质结构、配饰与鞋靴。若 `<Picture 1>` 为多视图设定图，声明所有视图代表同一角色；在 `retention_analysis` 中固定声明 `<Picture 1> defines character identity and outfit only, not opening composition or white background`。 |
| **原片主角表演源** `<Subject 2>` | `attribute_transfer` | 提取 `<Video 1>` 被替换主角的构图比例、站姿/移动步态、转头节奏、视线方向、微表情与持物姿态转移给 `<Subject 1>`；**必须显式列出排除项**（不迁移原片主角的面部、胡须、头盔/帽子、面具/护目镜、原服装及原随身旧物）。 |
| **局部替换道具/武器** `<Subject 3>` *(可选)* | `newly_introduced` | 当需要将原片主角手持或前景道具替换为指定新道具/武器时启用。写明新道具的几何结构、局部部件、材质表面与空间朝向；**若原片该镜头中手部/手指处于画外，必须显式声明手部保持在画外（`Keep hands and fingers out of frame just like <Video 1>` / `no extra disembodied hands`），严禁无中生有补出手指**。 |
| **保留特定配角** `<Subject 4>` *(可选)* | `fully_preserved` | 当原片中存在不希望被抹除或被同化的特定前景/中景配角（如中途入画或穿行遮挡的次要人物）时启用。写明其外观特征、入画/出画时间窗、运动方向、自然动态模糊及与 `<Subject 1>` 的前后遮挡关系，声明保持独立身份、不与 `<Subject 1>` 融合。 |
| **原片环境与背景载具/设施** `<Subject N>` | `fully_preserved` | 继承 `<Video 1>` 的空间环境、天气烟雾、景深层次与主辅光源演变。**默认原样保留背景中的大型载具、建筑或环境设施（`untouched`），除非用户明确要求替换，否则严禁擅自更改背景载具或环境主体**。 |
| **镜头与时序结构** `<Video 1>` | `fully_preserved` | 提供机位运动轨迹（推、拉、摇、移、环绕、手持震动）、景深虚实移焦（Rack Focus）时机、光线冷暖过渡及精确对齐 `17n + 5` 的连续时长，不新增额外切镜。 |

---

## 四、防参考图元素泄露与默认画面清洁规则

1. **防设定图自带道具/武器越界入画**：
   - 当角色全身设定图 `<Picture 1>` 中手握武器或大型道具，但当前镜头为近景/特写且原片手部在画外（或当前片段角色未持该物）时，必须在 `retention_analysis` 与 `detailed_description` 中显式禁止将该武器/道具提前带入画面（`Keep hands and any weapon below the frame edge; do NOT bring the weapon shown in <Picture 1>'s full-body views into this shot`）。
2. **防四视图拼版与白底泄露**：
   - 固定声明 `<Picture 1>` 仅提供角色身份与服装外观，严禁出现设定图纯白背景、多视图拼版、色卡或设定文字（`Do not display turnaround sheets or white reference backgrounds`）。
3. **默认去字幕、去水印、去品牌标志**：
   - 默认剔除源视频 `<Video 1>` 中的一切台词字幕、屏幕文字、播放器 UI、水印及片头片尾品牌 Logo（若已知原片存在具体字幕文本，在结尾禁止段点名 `completely omit "..."`）。
4. **默认镜头玻璃清洁（后期分工铁律）**：
   - 除非用户主动要求，**默认严禁在生成画面中出现附着在摄影机镜头玻璃上的雨水、雨滴、水珠或泥浆溅射效果**（此类镜头表面特效统一留给后期剪辑软件添加）。必须在 `retention_analysis`（环境项）与 `detailed_description`（开头风格段 + 结尾禁止段）三处明确写入：
     - `with clean camera glass (no water droplets, raindrops, or mud splatters on the lens).`
     - `Keep the camera lens completely clean with zero raindrops, water droplets, or mud splatters on the glass.`
     - `Do not add water droplets, raindrops, or mud splatters onto the camera lens.`

---

## 五、少前2 `NPR + PBR` 动态风格基底与分时间轴写法

### 1. 视频版 GFL2 `NPR + PBR` Style Prefix（置于 `detailed_description` 首段、`[Shot 1]` 之前）
严格采用《少女前线2：追放》动态混合渲染规范，将 NPR 面部/头发表现与 PBR 服装/装备材质统一融入 `<Video 1>` 的环境光照中：

```txt
Girls' Frontline 2: Exilium-inspired high-fidelity 3D anime cinematic, combining art-directed NPR facial and hair shading with stylized physically based materials: clean anime face geometry, controlled SDF-like facial shadows, subtle skin warmth, coherent fringe shadows, layered [具体瞳色] irises, sculpted hair locks and restrained directional highlights; existing clothing and equipment retain material-specific roughness, reflectance, subtle texture, thickness and contact shadows. Maintain stable character identity, material classes, local colors and texture scale throughout the clip, with smooth light- and view-dependent shadow and highlight transitions, coherent character-environment lighting with <Video 1>, restrained post-processing rather than constant bloom, and a completely clean camera lens with zero raindrops, water droplets, or mud splatters on the glass.
```

> **实测材质与轮廓细化补充（H3 实机验证）**：
> - **亮底/干净三渲二分离**：用受光面亮度差与暗面微暖色相转折（皮肤 `rose-beige`、白布 `cool lavender-gray`）分离形体，仅在发束交叠、蕾丝边、袜口、扣件和上眼睑保留贴近相邻暗部的极细结构线，画面最干净且无塑料感。
> - **丝袜/半透织物黄金质感写法**：当角色穿丝袜或半透袜时，补充写出固有色 + 同色系有色暗部（如 `muted umber-brown`）+ 正面迎光拉伸区微透底层肤色而边缘加密叠色（`subtle underlying skin translucency at stretched front planes with denser tinted edges`）+ 沿腿部曲面滑动的窄柔丝质高光带（`narrow soft sheen along leg curvature`）+ 独立成管、各自有清晰袜口（`two separate closed tubes, each with its own top edge, never merging`），可避免涂死成纯黑腿套、油亮塑料或双腿粘连。

### 2. `[Shot 1]` 分时间轴逐拍描述规范（融合 MiniMax 官方 `ref-en` + 电影光影/人物特写/动作链）
在 `[Shot 1]` 下按 **`From 0.00 to T1 seconds...`、`From T1 to T2 seconds...`** 逐拍展开（约 350–500 英文词），每拍写清：
- **构图与景深层次**：前景遮挡/道具、中景主体、远景环境的相对位置与虚实焦点状态（明确指出哪一拍发生 `rack focus` 虚实转换）。
- **动作链与运镜三要素**：起始姿态 → 动作路径（方向、幅度、速度）→ 可见结果 → 移交下一拍的状态；严格区分“人物自身转动/位移”与“摄像机环绕/推拉运动”。
- **微表情、手部与受光反应**：眉眼、唇部、视线方向的具体状态；手部在画外时明确写死 `out of frame`，手部入画持物时写清五指握持位置与零畸变要求；写明环境主光、轮廓光（rim light）与冷暖色温在脸部 SDF 阴影和 PBR 服饰材质上的跨帧响应。
- **结尾集中禁止段（`Do not...`）**：在 `[Shot 1]` 末尾独立成段，汇总写出所有针对原主角残留特征、字幕/Logo、设定图白底、立绘武器越界、跨装串服、背景载具保护及镜头玻璃雨滴泥点的负向约束。

---

## 六、标准六段式输出结构与实机调参备注

### 1. 正式提示词输出格式（独立 `txt` 代码块）

```txt
subject_definitions:
<Subject 1> is ...
<Subject 2> is ...
[按需包含 <Subject 3> .. <Subject N>]
<Video 1> provides ...

summary:
[reference generation] Recreate the continuous [X.XX]-second ...

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - ...
<Subject 2> (appears in [Shot 1]): attribute_transfer - ...
[对应列出其余标签]
<Video 1> (camera and temporal structure): fully_preserved - ...

detailed_description:
[GFL2 NPR + PBR 视频版 Style Prefix + 镜头清洁声明]

[Shot 1]

From 0.00 to [T1] seconds, ...

From [T1] to [T2] seconds, ...

From [T2] to [X.XX] seconds, ...

Do not ...

overall_soundscape:
[环境声与物理动作音效英文概括；无对白写 No dialogue or vocalization.]

non_diegetic_music:
[N/A. 或背景配乐说明]
```

### 2. 代码块外附带的实机工作流参数基线（仅供操作者参考，不写入英文提示词）
- **帧率与帧格**：锁定 `24fps`，单段帧数对齐 `17n + 5`（12GB 显存推荐 `39 / 56 / 73 / 90` 帧）。
- **分辨基线（12GB 显存稳态）**：输出分辨率 `1280×704`（`0.4 MP → 1.5x` 放大），参考图 `0.5 MP`。
- **段间衔接设置**：同装顺接段开启 `H3 ClipStream`（`22` 帧尾帧潜空间接续）；跨装转场段双方均设为 `Force Initial`，并在源视频预留 `0.40–0.70s`（10–16 帧）动作重叠窗交由后期剪辑转场。
- **`h3_character_swap_pro4500_1000` 双采样器强度区间**：
  - **纯换人 + 保留原背景/原道具结构**：推荐 **Pass 1 `0.75–0.90` / Pass 2 `0.60–0.80`**；
  - **含局部道具/武器大幅改型或复杂多主体共存**：推荐下调至 **Pass 1 `0.55–0.65` / Pass 2 `0.35–0.50`**，以释放模型对新道具几何结构的改绘自由度。
- **12GB 显存 + 32GB 主机内存跑 `v2.5` 两采长视频的实测防崩经验**：
  - **全身动作/换装画幅选择**：需从头到脚完整保留全身与表情时优先 `9:16`（`704×1280`）；`16:9` 在兼顾脚部动作时容易把上半身与面部裁出画外，影响 `ClipStream` 接续。
  - **防 `vae.py` 帧缓冲访问冲突与 `hostbuf_file_reader_read failed`**：两采 8s（192 帧 `704×1280`）在进入 `MiniMaxH3VideoVAE.decode_temporal` 分配约 2GB 帧缓冲前，若 `MiniMaxH3`（~20GB）与 `Qwen3VL`（~15GB）仍驻留主机缓存，易撞上 Windows 虚拟提交上限。建议在二采采样器输出与 `VAEDecode` 之间串联 `easy cleanGpuUsed` 强制先卸载大模型再解码；连续跑多段时每跑完 1–2 段调用 `/free` 或重启 ComfyUI 释放虚拟内存。
  - **多段 `ClipStream` 无损拼接**：首段取 `MiniMaxClipBinDualSaver` 导出的全帧 `video_二采.mp4`，后续接续段取工作流裁去前 2 帧重叠的 `2采裁剪` 成片（`ffmpeg -c copy` 拼接）即可保持 24fps 平滑无缝衔接。
