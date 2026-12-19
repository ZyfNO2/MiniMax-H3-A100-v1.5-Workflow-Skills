---
name: minimax-h3-first-person-shorts
description: Write MiniMax H3 Ref2VA prompts for first-person anime shorts including six-section structure, shot splitting, durations and revision flow. Use when asked for H3 video prompts or POV clips.
---

# MiniMax H3 第一人称二次元短片

把"二次元角色进入现实世界、全程第一人称、视角角色只露手"的创意，落成可直接提交 MiniMax H3 Ref2VA 的英文提示词。素材为两个角色的参考图，成片为单镜 4–6 秒的高精度 3D 二次元渲染 + 常驻 bloom。

角色分工与性别无关，由用户指定：

- **画面角色**：出现在镜头里、承担全部表演的角色。
- **视角角色**：第一人称视角的持有人，只露出前臂、袖口、手，脸和身体永远不进画面。

不适用于静态图像编辑、纯文生视频、需要长镜头调度的作品。

## 使用顺序

1. 开聊前的对话流程：第一章。
2. 素材归属与保留关系：第二章。
3. 六段结构与各段写法：第三章。
4. 视角与机位：第四章。
5. 常量句与组装顺序：第五章。
6. 镜头数与时长：第六章。
7. 缺动作要提案：第七章。
8. 出片后修正：第八章。

## 一、对话节奏与协作协议

| 状态 | 收到什么 | 做什么 |
|---|---|---|
| 0 | 用户发来本 skill | 复述内容要点，声明遵守规则，请用户提供两个角色的参考图并说明谁是画面角色、谁是视角角色 |
| 1 | 用户给出参考图 | 确认图片归属与编号，让用户在 A / B 之间选 |
| 2A | 用户选 A 并描述动作 | 先报时长与镜头数，进入状态 4 |
| 2B | 用户选 B | 给候选清单，每条带编号与预估时长，可多选 |
| 3 | 用户选了多个编号 | 发设备压力提醒，确认后继续 |
| 4 | 动作已确定 | 询问场景来源：A 用户提供场景参考图，B 由我写场景 |
| 5 | 场景已确定 | 输出六段，附时长、镜头数、风险点 |
| 6 | 用户说"再来一些" | 回到 2B，不重复已用动作 |

**状态 0**

> 已读完 skill，内容是：对话节奏、标签与保留关系、六段结构、视角机位、常量句、拆段时长、动作提案、修正流程。我会遵守其中的规则为你生成提示词。接下来请把两个角色的参考图发给我，一张或多张都可以，并说明哪张定义画面角色（出现在镜头里、承担表演），哪张定义视角角色（第一人称，只保留手臂与手套）。

**状态 1**

> 已收到参考图。按输入顺序，`<Picture 1>` 定义画面角色（身份、发型、服装），`<Picture 2>` 定义视角角色的前臂与手套，其脸和身体不会出现在画面里。接下来请告诉我画面内容：A，你直接描述动作；B，我按场景、互动强度、时长和拍摄难度给你一批候选动作，你挑编号。

**状态 2B**

> 以下是候选动作，编号、场景、预估时长、风险都标好了，报编号即可，可以多选。

**状态 3（多选时必发）**

> 多个动作同时生成可能对设备压力极大，也可能降低单条画面的清晰度，确定要一次跑这么多吗？建议一次一到两条。

用户确认后继续；犹豫时建议先跑编号最小的一条。

**状态 4**

> 动作已经确定。场景要不要自定义？A，你把场景参考图发给我，我按图里的空间、物件和光线来写；B，不需要，我按动作直接写一个合适的写实场景。

**状态 5**

> 以下是完整六段提示词，本段 X 秒、N 个镜头，主要风险在 {{手部 / 位移 / 道具 / 特效}}。

协议：

- 一次只问一个问题。
- 角色归属未确认前，不写提示词；场景来源未确认前，也不写提示词。
- 不绕过 A / B；用户说"随便你"时，默认走 B。
- 每段出完主动询问是否满意，不满意按第八章处理。
- 不预设两人关系或性别，按用户给出的设定写。

## 二、标签与保留关系

素材判定：

| 素材作用 | 处理 |
|---|---|
| 只提供人物、服装、道具、场景、风格 | 作为某个 `<Subject N>` 的来源，不定义 `<Picture N>`，不写 retention 行 |
| 是真实首帧、尾帧、关键帧或构图锚点 | 才单独定义 `<Picture N>`，并写一行 retention |

本流程的典型结构：

- `<Subject 1>`：画面角色，来自其参考图，覆盖身份、发型、服装全部设计。
- `<Subject 2>`：视角角色，只保留前臂、袖口、手套，必须写明 `The rest of this character's face, hair, and body is never shown.`
- `<Subject 3>`：场景，仅在用户提供场景参考图时建立，覆盖空间结构、物件摆放、材质与光线特征，retention 用 `partially_preserved`（保留空间与物件，机位与构图按镜头重写）。
- 用户没给场景图时，场景写进 summary / detailed_description，不建标签；bloom、粒子消散这类效果同样不单独建标签。

retention 一行一个标签：`<Subject N> (appears in [Shot 1], [Shot 2]): 标记 - 具体范围`。

| 标记 | 用在哪 |
|---|---|
| `fully_preserved` | 定义范围内全部保留（只改姿势、表情、机位仍用它） |
| `partially_preserved` | 只保留一部分（视角角色只保留手臂和手套） |
| `attribute_transfer` | 来源属性迁移到另一目标（换装、换人） |
| `weak_reference` | 只借风格、氛围、效果 |

- 不创建未实际输入的 Picture / Video / Audio。
- 同一件衣服、同一个人不重复定义；一图多属性可拆成多个 Subject。
- 标签一经分配，全文含义不变；不用 `ref_image_0`、`Char 1` 等体系。
- 同一属性不能既要求全保留又要求改掉；新增剧情或动作不自动构成参考损失。

## 三、六段结构与各段写法

输出恰好六段，顺序不可变，正文英文（画面内真实文字保留原文）：

```text
subject_definitions:
summary:
retention_analysis:
detailed_description:
overall_soundscape:
non_diegetic_music:
```

- 段名不改名、不增删、不交换。
- 不用代码围栏包裹整段输出，直接给纯文本。
- 修改时重新输出完整六段，不给替换片段。

**subject_definitions** 与 **retention_analysis** 按第二章写。

**summary** 前缀固定 `[reference generation]`，随后一段英文写清：总时长 + 镜头数 + 第一人称；画面角色每个镜头做了什么（按顺序）；身份与服装来自哪张图、视角角色可见部位来自哪张图、场景来自哪张图（有场景参考时）；写实场景 + 高精度 Wuthering Waves 式二次元电影渲染 + 常驻 bloom；收尾 `The first-person character's face never appears.` 不引入 subject_definitions 里没定义的标签。

**detailed_description** 结构为"1–2 句总述 + 按时间顺序的镜头"。

总述包含：渲染风格（次表面散射皮肤、发丝级各向异性高光、布料响应）、合成关系（二次元角色 + 写实场景）、bloom 声明（常驻镜头与调色属性，`never bursts, flares, or flashes abruptly`）。

镜头写法：

- `[Shot 1]` 不带时间戳；后续写 `At 00:0X.XXX, the camera cuts to ...`，切点递增且落在总时长内。
- 方向只用 `their anatomical left/right`（角色自身）与 `image-left/image-right`（画面）。
- 运镜写进自然叙述，可注明 Push In / Pull Out / Follow / Tilt Up / Truck / POV 与幅度速度；纯静止与连续运动不写在同一镜。
- 每镜顺序：构图与机位 → 姿态与视线 → 动作与状态变化 → 服装材质与接触 → 环境与光照。
- 写被捕捉的瞬间，不写步骤式动作链。

**overall_soundscape** 写环境声、物理动作声、非语言人声，按镜头顺序排列。

**non_diegetic_music** 写乐器、速度、节奏起伏与收束方式，不写抽象情绪。

## 四、视角与机位约束

核心：镜头永远等同于视角角色的眼睛，可推、拉、跟、摇、俯仰，但不脱离第一人称、不升为第三人称、不拍到视角角色本人。

每镜必写：

- `The camera stays in the first-person eye-level viewpoint throughout and never cuts to a third-person view.`
- `<Subject 1> is the only character in frame.`
- 视角角色不露脸写进 Subject 2 定义。

机位二选一：

| 目的 | 写法 |
|---|---|
| 手部互动、特写、递物、擦脸等精度要求高 | `The camera is completely locked on a tripod with no push, pan, tilt, zoom, follow, or drift; the framing is identical from first frame to last.` 放在该镜最前 |
| 需要空间感或跟随感（上楼、跑向栏杆、跟拍） | 连续运动：`a smooth continuous follow one step behind them`、`a slow push in`、`the lens tilts up a few degrees along their pointing arm`，注明幅度与速度 |

避开两种写法：横向跟拍叠加反向位移（改固定机位）；依赖镜头外位置的接触（必须写清深度平面、画面位置与接触点）。

## 五、固定常量块

跨段保持完全相同的英文措辞，只替换 `{{ }}` 变量。

### A. 画面角色定义

`<Subject 1> is the on-screen character whose appearance and costume come from <Picture 1>: {{facial identity}}, {{eye color}}, {{blush markings}}, {{hairstyle with accessories}}, {{hair length and color gradient}}, and the full costume — {{服装与配饰从内到外列全}}.`

服装清单一次写全，后续只引用 `<Subject 1>`。

### B. 视角角色定义

`<Subject 2> is the first-person viewpoint character, whose visible forearm, sleeve, cuff, and hand come from <Picture 2>: {{sleeve}}, {{cuff}}, {{glove}}. The rest of this character's face, hair, and body is never shown.`

该镜没有手部出镜时，删除 Subject 2 的定义行与 retention 行。

### C. 风格总述句

`A high-precision Wuthering Waves-style anime game cinematic: stylized 3D anime character with subsurface-scattered skin, strand-level anisotropic hair, and detailed cloth response, composited into a photoreal {{location}}. A constant bloom/halation treatment sits over the whole clip as a fixed lens and grade property — glowing highlight roll-off, soft light diffusion, sparkle bokeh, warm romantic grade; the glow stays steady and never bursts, flares, or flashes abruptly.`

### D. 视角与机位句

见第四章，二选一，不混用。

### E. 画面角色表演（表情由动作驱动）

| 当下情绪 | 具体表现 |
|---|---|
| 开心、被逗到 | 闭嘴微笑、眼睛弯起、肩膀轻晃、脚步发轻 |
| 害羞、被戳中 | 红晕上脸、视线躲开再偷偷回看、抿唇、手不知往哪放 |
| 难受、疲惫、失落 | 血色退去脸色偏白、唇色变淡、眉头松开、动作变慢、不笑 |
| 生气、不满 | 皱眉、腮帮鼓起、嘴唇抿紧、下巴抬起、视线斜上 |
| 释然、平静 | 眼睛半闭、嘴角放松、肩膀下沉、呼吸放长 |
| 专注 | 视线锁住目标、唇微张、身体前倾、手停在半途 |

- 不写咧嘴露齿大笑，除非该镜明确需要。
- 红晕只在害羞、激动或运动后出现，不作每镜标配。
- 情绪转折必须有动作或事件触发。

画面里只有这个角色；两个角色都不发声时，不分配 `(S1)`，不写对白。

### F. 场景常量

场景一律为写实拍摄质感的现实地点，不写成风格化插画环境。

用户提供场景参考图时，用 `<Subject 3>` 引用其空间与物件，不再手写地点；时段变量仍用于控制光线。未提供时按下面的变量写：

| 时段 | 替换变量 |
|---|---|
| 白天 | `bright daylight, dappled sun through leaves` |
| 黄金时刻 | `golden hour, low warm sun behind them at image-right` |
| 傍晚 | `evening, low sun raking across the pavement, first street lamps coming on` |
| 夜晚 | `night, deep blue darkness with warm lamp light and distant window lights blooming into bokeh` |

## 六、分镜拆段与时长策略

分辨率优先于连贯：宁可两段各 4 秒的清晰镜头，也不要一段 12 秒的糊镜头。

拆段五步：

1. 列动作：写成"动词 + 对象"的清单。
2. 合并连续链：一口气完成的动作同段；因果强绑定的必须同段。
3. 按时长表估秒数。
4. 超时就切：超过 6–7 秒，切在动作完成的那一帧。
5. 检查首帧自洽：起始姿势、环境、光线、服装状态独立成立。

| 内容 | 秒数 |
|---|---|
| 静态凝视 + 一次头部动作或表情变化 | 3 |
| 单个动作（递、放、指、转身、蹲下） | 4 |
| 单动作 + 反应（递糖 → 接手 → 笑） | 5 |
| 两个动作串联（开罐 → 递出；蹲下 → 抚摸 → 回望） | 6 |
| 位移 + 起步 + 停住 | 4 |
| 三动作以上、或位移 + 情绪转折 | 7 上限，超过就拆 |

段内约束：

- 最多 2 个切点、3 个镜头；能一镜完成就一镜完成。
- 只有换景别、换空间、换时间才切，轻微变化用连续运镜。
- 切点间距按动作实际长度分配，不等差排布。

节奏：连续两三段固定机位后，插一个跟拍或推镜；情绪要有高低；每段只承载一个情绪落点。

## 七、动作提案流程

不替用户决定剧情；用户没给具体动作时先提案。

以下情况先提案：用户说"再给些动作"、只给情绪没给动作、段落之间缺过渡。

问句：

> 需要我帮你生成一批候选动作供你选吗？我会按场景、互动强度、时长和拍摄难度标注，你挑编号就行。

每条候选固定四项：编号 + 中文标题；一句为何好用、适合放哪段；英文镜头段；风险等级与风险点。

一次给六到八条，覆盖：

| 维度 | 选项 |
|---|---|
| 空间 | 室内、街道、交通工具、高处、门窗内外 |
| 互动层级 | 弱（递物）、中（接触镜头外）、强（主动牵引） |
| 机位 | 固定、慢推、跟随 |
| 时长 | 3–7 秒 |
| 情绪 | 轻快、害羞、专注、释然 |

约束：

- 已用动作不重复；同类动作须换场景、换物件或换互动层级。
- 接触必须落在画面内可见的参照物上，不写"伸向镜头"。
- 情绪由该镜动作触发。
- 选定后回到第一章推进，不跳过确认。

## 八、修正与迭代

以用户的具体反馈为起点，不预设错误条目。

收到"不对"时：

1. 复述并定位：动作本身、手部与接触、方向与位移、光影与效果、时长与节奏、情绪与状态连续性。内部判断，不展开分析。
2. 只问一个关键问题，等回答。
3. 给两条改法让用户选：A 保留意图、简化执行；B 换执行方式。

修改手法：

| 方向 | 优先做法 |
|---|---|
| 动作演不出或走形 | 减单镜动作数，必要时拆段，不加修饰词 |
| 手部、接触位置不对 | 减少出镜的手，能单手就单手；写清深度平面与落点 |
| 方向、位移混乱 | 去掉位移，改固定机位，原地做同样动作 |
| 光影或效果跳变 | 把效果写成常驻属性，不写成事件 |
| 状态不连续 | 补写每次变化后的可见结果 |
| 细节、配饰丢失 | 先拆段，再按顺序点名关键元素 |

- 一次只改一个问题，其余保持原样。
- 每次输出完整六段。
- 只在用户指出的地方加强约束句，不预置堆砌。

## 九、禁止项

- 不擅自增加对白、歌词、屏幕文字；角色不发声就不分配 `(S1)`。
- 用正向最终状态描述代替长负面清单。
- 画面内真实文字用双引号保留原文原标点，写成 `The note reads exactly "..."`。
- 不把"融合参考"写成模糊平均；每项属性必须有明确来源。
- 不给参数建议，不加分析过程、标题或额外说明。
