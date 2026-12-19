---
name: minimax-h3-gfl2-first-person-shorts
description: 为 MiniMax H3 Ref2VA 编写少女前线2：追放 NPR + PBR 混合渲染风格的第一人称短片提示词，包含六段结构、机位、分镜时长、动作提案与修正流程；保持角色和材质跨帧一致。
---

# MiniMax H3 第一人称二次元短片（少女前线2：追放渲染风格）V3

把"二次元角色进入现实世界、全程第一人称、视角角色只露手"的创意，落成可直接提交 MiniMax H3 Ref2VA 的英文提示词。素材为两个角色的参考图，成片优先为单镜 4–6 秒的少前2式高精度 3D 写实二次元 NPR + PBR 混合渲染，默认克制后期。目标是迁移渲染体系，不改角色设计、剧情关系或世界观。默认保留角色进入写实世界的原任务定位；用户明确指定游戏内环境时可使用统一的少前2式 PBR 三维环境。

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

> 动作已经确定。场景要不要自定义？A，你把场景参考图发给我，我按图里的空间、物件和光线来写；B，不需要，我按动作直接写一个适合动作的写实场景（若已指定游戏内环境，则按其三维 PBR 表现编写）。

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
| 只提供人物、服装、道具、场景、风格 | 作为某个 `<Subject N>` 的来源，实际输入图号仅作来源引用，不为图本身单独定义 `<Picture N>` 或写 retention 行；已定义的 Subject 仍需 retention |
| 是真实首帧、尾帧、关键帧或构图锚点 | 才单独定义 `<Picture N>`，并写一行 retention |

本流程的典型结构：

- `<Subject 1>`：画面角色，来自其参考图，覆盖身份、发型、服装全部设计；固有色、结构与渲染光影解耦，原参考的光源、姿势、背景与画风不自动锁定。
- `<Subject 2>`：视角角色，只保留前臂、袖口、手套，必须写明 `The rest of this character's face, hair, and body is never shown.`
- `<Subject 3>`：场景，仅在用户提供场景参考图时建立，覆盖空间结构、物件摆放、材质与光线特征，retention 用 `partially_preserved`（保留空间与物件，机位与构图按镜头重写）。
- 用户没给场景图时，场景写进 summary / detailed_description，不建标签；bloom、粒子消散这类效果同样不单独建标签，仅在本次需要时描述。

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

**summary** 前缀固定 `[reference generation]`，随后一段英文写清：总时长 + 镜头数 + 第一人称；画面角色每个镜头做了什么（按顺序）；身份与服装来自哪张图、视角角色可见部位来自哪张图（实际出镜时）、场景来自哪张图（有场景参考时）；写实场景（或用户明确指定的游戏内三维场景） + 少前2 NPR + PBR 混合电影渲染 + 稳定材质与受控后期；收尾 `The first-person character's face never appears.` 不引入 subject_definitions 里没定义的实体标签；实际输入图号可仅作为来源引用。

**detailed_description** 结构为"一段简洁风格总述（通常 2–4 句） + 按时间顺序的镜头"。

总述使用第五章 C 的少前2混合风格基底：NPR 面部与发束、风格化皮肤、PBR 服装装备、人物环境光照融合与跨帧一致性；按实际可见材质、场景及动作适配。默认克制后期，不强制 bloom 或暖色调。

镜头写法：

- `[Shot 1]` 不带时间戳；后续写 `At 00:0X.XXX, the camera cuts to ...`，切点递增且落在总时长内。
- 方向只用 `their anatomical left/right`（角色自身）与 `image-left/image-right`（画面）。
- 运镜写进自然叙述，可注明 Push In / Pull Out / Follow / Tilt Up / Truck / POV 与幅度速度；纯静止与连续运动不写在同一镜。
- 每镜顺序：构图与机位 → 姿态与视线 → 动作与状态变化 → 服装材质与接触 → 环境与光照。
- 写被捕捉的瞬间，不写步骤式动作链。
- 各镜只补充与实际动作相关的材质、受光和遮挡变化；常量风格基底只写一次，不在每镜重复长段。

**overall_soundscape** 写环境声、物理动作声、非语言人声，按镜头顺序排列。

**non_diegetic_music** 写乐器、速度、节奏起伏与收束方式，不写抽象情绪。

## 四、视角与机位约束

核心：镜头永远等同于视角角色的眼睛，可推、拉、跟、摇、俯仰，但不脱离第一人称、不升为第三人称、不拍到视角角色本人。

每镜必写：

- `The camera stays in the first-person eye-level viewpoint throughout and never cuts to a third-person view.`
- `<Subject 1> is the only fully depicted character in frame; only the viewpoint character’s hands and forearms may enter the shot when required.`
- 视角角色不露脸写进 Subject 2 定义。

机位二选一：

| 目的 | 写法 |
|---|---|
| 手部互动、特写、递物、擦脸等精度要求高 | `The camera is completely locked on a tripod with no push, pan, tilt, zoom, follow, or drift; the framing is identical from first frame to last.` 放在该镜最前 |
| 需要空间感或跟随感（上楼、跑向栏杆、跟拍） | 连续运动：`a smooth continuous follow one step behind them`、`a slow push in`、`the lens tilts up a few degrees along their pointing arm`，注明幅度与速度 |

避开两种写法：横向跟拍叠加反向位移（改固定机位）；依赖镜头外位置的接触（必须写清深度平面、画面位置与接触点）。

## 五、固定常量块

同一系列跨段保持已确认的角色、服装与核心渲染措辞一致，只替换 `{{ }}` 变量及实际改变的光照、场景、可见材质和动作；不定义不存在的属性或设备。

### A. 画面角色定义

`<Subject 1> is the on-screen character whose appearance and costume come from <Picture 1>: {{facial identity}}, {{eye color}}, {{blush markings if part of the permanent design}}, {{hairstyle with accessories}}, {{hair length and color gradient}}, and the full costume — {{服装与配饰从内到外列全}}.`

服装清单一次写全，后续只引用 `<Subject 1>`。

### B. 视角角色定义

`<Subject 2> is the first-person viewpoint character, whose visible forearm, sleeve, cuff, and hand come from <Picture 2>: {{sleeve}}, {{cuff}}, {{glove}}. The rest of this character's face, hair, and body is never shown.`

整段所有镜头均没有手部出镜时，删除 Subject 2 的定义行与 retention 行；部分镜头出镜时保留定义，只在 retention 标出实际出镜镜头。

### C. 风格总述句

以下为同一系列可复用的 Style Prefix，放在 detailed_description 的 [Shot 1] 之前；保持核心分区、融合和稳定性逻辑，随本次可见材质及景别适配。不要将术语当作可执行 Shader 或要求模型生成贴图。

`Girls' Frontline 2: Exilium-inspired high-fidelity 3D anime cinematic, combining art-directed NPR facial and hair shading with stylized physically based materials: clean anime face geometry, controlled SDF-like facial shadows, subtle skin warmth, coherent fringe shadows, layered irises, sculpted hair locks and restrained directional highlights; existing clothing and equipment retain material-specific roughness, reflectance, subtle texture, thickness and contact shadows. Maintain stable character identity, material classes, local colors and texture scale throughout the clip, with smooth light- and view-dependent shadow and highlight transitions, coherent character-environment lighting, and restrained post-processing rather than constant bloom. Composite the characters into a physically lit {{location}} with shared light direction, plausible contact and cast shadows, matching ambient color, and a consistent exposure response.`

- 画面角色若为少前2式渲染，则视角角色可见手部、手套及袖口使用同一混合渲染逻辑；保留参考本身设计，不随意更改材质种类。
- 不默认增加枪械、战术装备、伤痕、冷色军事色调或游戏角色特征；场景、情绪及道具由本次动作决定。
- 保持三维体积与艺术化面部阴影，避免纯硬边赛璐珞、真人面部毛孔、统一塑料高光、粗黑描边和过度泛光。使用正向描述优先。

#### 动态 NPR + PBR 稳定性

- **面部时序**：保持脸型、五官、虹膜结构和肤色连续；NPR 面部阴影随头部转向及实际光源平滑过渡，不逐帧跳变、游移或改变脸型；刘海投影随遮挡关系自然移动。
- **头发与皮肤时序**：雕塑式发束分组和固有色稳定，带状高光随曲面朝向与视角连贯移动；裸露皮肤保持克制反光、相同材质表现，不在运动中出现蜡质或真人皮肤纹理。
- **PBR 材质时序**：服装及装备的材质类别、固有色、粗糙度观感、纹理尺度和配件结构跨帧连续；光泽和阴影可随光源、观察角度、动作及遮挡合理变化，不漂移、闪烁或突然改质。织纹与缝线随布料一起变形，硬件维持刚性与连接位置；发梢和衣摆按动作自然响应。**丝袜/半透袜类实测补充**：写明固有色（如深灰棕）+ 同色系有色暗部（`muted umber-brown`）+ 迎光拉伸区微透底层肤色而边缘加密叠色（`subtle underlying skin translucency at stretched front planes with denser tinted edges`）+ 沿腿部曲面的窄柔丝质高光带（`narrow soft sheen along leg curvature`）+ 清晰弹性袜口；左右独立成管不粘连、不涂成死黑不透明块或塑料反光。
- **亮景三渲二轮廓分离（实测校准）**：浅色或明亮环境下，形体靠受光面亮度差与暗面微弱暖色相转折（如皮肤 `rose-beige`）分开，仅在发束交叠、蕾丝边、袜口、扣件和上眼睑保留贴近相邻暗部的极细结构线，避免粗黑外轮廓与塑料光泽。
- **统一光照与合成**：人物、可见手部、道具和环境共享同一光源方向、环境色、接触阴影与曝光逻辑；允许剧情所需的照明变化，不锁死阴影位置，不用强泛光遮挡面部和材质。
- **连续性与后期**：同一片段保持混合渲染风格、曝光响应与调色基线稳定；默认克制 bloom、halation、雾及镜头光效，只有剧情或用户明确要求时才增强。连续片段依据已确认的前一段状态承接；跨镜保留身份和材质基线，允许真实场景与机位带来的光影变化。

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

画面里只有画面角色完整出现，视角角色只在需要时露手及前臂；两个角色都不发声时，不分配 `(S1)`，不写对白。

### F. 场景常量

默认采用写实拍摄质感的现实地点，保留原版的二次元角色进入现实世界定位。若用户明确要求游戏内场景，则使用少前2式高精度 PBR 三维环境（按实际空间表现合理材质、尺度与照明），不自动换成军事废墟或二维插画。人物和环境光照一致；环境的写实不等于面部真人化。

用户提供场景参考图时，用 `<Subject 3>` 引用其空间与物件，不再手写地点；时段变量仍用于控制光线。未提供时按下面的变量写：

| 时段 | 替换变量 |
|---|---|
| 白天 | `bright daylight, dappled sun through leaves` |
| 黄金时刻 | `golden hour, low warm sun behind them at image-right` |
| 傍晚 | `evening, low sun raking across the pavement, first street lamps coming on` |
| 夜晚 | `night, readable dark tones with local lamp light, subtle distant window highlights and restrained bokeh where appropriate` |

## 六、分镜拆段与时长策略

分辨率优先于连贯：宁可两段各 4 秒的清晰镜头，也不要一段 12 秒的糊镜头。

拆段五步：

1. 列动作：写成"动词 + 对象"的清单。
2. 合并连续链：一口气完成的动作同段；因果强绑定的必须同段。
3. 按时长表估秒数。
4. 超时就切：超过 6–7 秒，切在动作完成的那一帧。
5. 检查首帧自洽：起始姿势、环境、光线、服装状态独立成立；连续片段承接已确认的角色材质、服装状态、光源逻辑及上一段动作结果。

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
| 光影或效果跳变 | 保持曝光和材质基线稳定，明确光源与遮挡引起的连续变化；剧情未要求的突然泛光或闪烁移除 |
| NPR 面部阴影、头发高光漂移 | 保持发束、脸部固有特征及阴影逻辑，明确实际转头与光源关系，不锁死阴影位置 |
| PBR 材质或纹理漂移 | 点名实际出错的表面及其稳定的材质、粗糙度观感与结构，优先简化镜头而非叠词 |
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


出稿前核对：六段、编号与 retention 对应；第一人称仅露允许部位；画面角色及服装连续，NPR 面部、头发与 PBR 材质融合，光照和后期无无依据跳变；镜头与时长沿原规则。

## 十、画风规范的技术参考（供维护，不进入正式提示词）

本节仅记录固定画风的来源。Skill 正常运行时不要求访问外部网页，也不在最终六段提示词中输出参考文献。

### 美术目标与官方团队访谈

1. 游戏葡萄：《少女前线2：追放》美术团队：我们怎么理解3D二次元（2022） — [TapTap](https://www.taptap.cn/moment/240796938767699435)；[转载](https://www.magesbox.com/article/detail/id/1851.html)。用于确定写实二次元、混合渲染方向及头部与身体的材质衔接问题。
2. 机核：《七年后，我们再次和〈少女前线〉制作团队深聊》 — [访谈](https://www.gcores.com/articles/192957)。用于理解头部、皮肤的艺术化处理与服装、场景的 PBR 表现逻辑。
3. 游戏葡萄：《2026年，头部大作怎么都在做写实二次元？对话〈少前2〉美术团队》 — [TapTap](https://www.taptap.cn/moment/765417765036099071)。用于校准混合渲染的自由度与材质多样性；早期颈肩简化方案不应被强制用于所有现代角色。

### 第三方技术美术分析与还原

4. 《效果还原-少女前线2：追放 Vepley角色渲染分析》 — [文章转载](https://cg-x.com/1565.html)。用于理解 RMO、法线与 Ramp 的角色材质表现、面部 SDF、头发球形法线与眼睛独立阴影/高光处理。
5. 框Ko：《少前2 主观渲染方案 PBR+NPR卡通渲染》 — [知乎原文](https://zhuanlan.zhihu.com/p/503567014)；[文章转载](https://www.10100.com/article/5640201)；[作者演示](https://www.bilibili.com/video/BV13R4y1K7BL/)。用于补充分材质表现、主观阴影、各向异性高光与轮廓处理思路。

注意：上述第三方方案分析的是特定版本、模型或个人还原，不视为当前游戏官方 Shader 源码。本文英文风格基底及动态扩展是面向 H3 的视觉描述归纳，不是可执行 Shader；其中亮底轮廓分离、极细结构线与丝袜/半透织物的透肤高光质感写法已经过本机 MiniMax H3（`DasiwaMinimaxH3_dasiwaHybridV2_int8`，`704×1280`）实机出片验证有效。若后续测试出现偏差，应优先调整可见光影与材质描述，不改变角色身份或通用任务流程。
