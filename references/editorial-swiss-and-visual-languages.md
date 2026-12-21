# 编辑杂志、瑞士国际主义与 26 种无图原生视觉语言（Editorial, Swiss & Drawn Visual Languages）

本手册融合 `guizang-ppt-skill` 的高品位排版系统（电子杂志 × 电子墨水、瑞士国际主义锁定模式、OKLCH 品牌配色约束、CleanShot X 截图装裱与互动 Web 演示）与 `slides_maker` 的 26 种无图原生绘形视觉语言，让 `human-craft-ppt` 在「有 AI 生图」「有真实产品截图」「纯无图高格调」与「交互式 Web 演示」四种需求下都保持顶级设计水准。

---

## 一、流派 V9：电子杂志 × 电子墨水（Magazine × E-Ink）

**气质对标**：Monocle / 独立人文期刊 / 高质感科技深度分享。
**核心反 AI 味纪律**：**零投影、零悬浮卡片、零无意义装饰圆角盒**。整页层次完全靠「衬线大标题 + 无衬线正文 + 等宽元数据」的字族对比、大面积纸感留白和干净摄影撑起。

### 1. 五套精调主题色板（严禁混搭不同主题的底色与墨色）

| 主题 ID | 名称 | 适用场景 | `--paper` | `--ink` | `--accent` | `--accent-ink`（小字） | `--accent-on`（色块上字） |
|---|---|---|---|---|---|---|---|
| `ink-classic` | 墨水经典（默认） | 通用分享、商业发布、科技产品 | `#f1efea` | `#0a0a0b` | `#111111` | `#111111` | `#f1efea` |
| `indigo-porcelain` | 靛蓝瓷 | AI / 技术 / 数据 / 深度研究 | `#f1f3f5` | `#0a1f3d` | `#315d93` | `#315d93` | `#f1f3f5` |
| `forest-ink` | 森林墨 | 文化 / 可持续 / 行业观察 | `#f5f1e8` | `#1a2e1f` | `#2e6b4f` | `#2e6b4f` | `#f5f1e8` |
| `kraft-paper` | 牛皮纸 | 书评 / 人文 / 历史 / 手作 | `#eedfc7` | `#2a1e13` | `#9b5a2e` | `#804212` | `#eedfc7` |
| `dune` | 沙丘 | 设计 / 艺术 / 建筑 / 创意私享 | `#f0e6d2` | `#1f1a14` | `#8f7650` | `#705833` | `#f0e6d2` |

### 2. 排版与节奏硬规则
- **三字族分工**：大标题/金句/巨数用**衬线**（`Noto Serif SC` / `Songti SC` + `Playfair Display`）；正文与步骤用**无衬线**（`PingFang SC` / `Noto Sans SC` + `Inter`）；页眉/页码/代码标签用**等宽**（`IBM Plex Mono` / `JetBrains Mono`）。
- **页眉（`.chrome`）与引言（`.kicker`）严禁同义重复**：`.chrome` 是稳定的跨页栏目标签（如 `Act II · Workflow`），`.kicker` 是本页独一份的短钩子（如 `BUT` / `一个人，做了什么。`），绝不互相翻译。
- **深浅与 Hero 节奏硬规则**：
  - 每页显式归类为 `hero dark` / `hero light` / `light` / `dark` 之一；
  - **禁止连续 3 页以上同主题**；8 页以上必须同时有 `>= 1` 页 `hero dark` 与 `>= 1` 页 `hero light`，且必须穿插 `dark` 正文页；每 3–4 页插 1 页 `hero`（封面/幕封/问题/金句）。
- **10 大杂志骨架**：① Hero Cover 开场封面、② Act Divider 章节幕封、③ Big Numbers 数据大字报（3×2）、④ Quote + Image 左文右图（7:5，左列 flex space-between，右图自然顶对齐且与正文齐平，禁止 `align-self:end`）、⑤ Image Grid 多图对比（固定统一高度 `height:22vh–26vh`，禁用奇葩原图 `aspect-ratio`）、⑥ Pipeline 两列流水线（单行 `<= 5` 步）、⑦ Hero Question 悬念提问页、⑧ Big Quote 衬线金句页、⑨ Before/After 并列对比（旧列弱化 `opacity:0.55`）、⑩ Lead Image + Side Text 图文混排（8:4）。

---

## 二、流派 V10：瑞士国际主义锁定模式（Swiss International Locked Mode）

**气质对标**：Massimo Vignelli / Helvetica Forever / 瑞士网格海报。

### 1. 五条不可妥协的视觉铁律
1. **100% 无衬线 + 单一高亮色**：全套只用统一高级灰阶底面（`--paper: #fafaf8` / `--grey-1: #f0f0ee` / `--grey-2: #d4d4d2` / `--grey-3: #737373` / `--ink: #0a0a0a`）+ **唯一 1 个高饱和锚点色**（禁止混搭两个高亮色）：
   - `ikb` 克莱因蓝（默认，通用/科技/设计）：accent `#002FA7` / accent-ink `#002FA7` / accent-on `#ffffff`
   - `lemon` 柠檬黄（活力/消费/零售）：accent `#FFD500` / accent-ink `#7a5f00` / accent-on `#0a0a0a`
   - `lemon-green` 柠檬绿（生态/未来/Z世代）：accent `#C5E803` / accent-ink `#4a6400` / accent-on `#0a0a0a`
   - `safety-orange` 安全橙（工业/警示/硬核发布）：accent `#FF6B35` / accent-ink `#c2410c` / accent-on `#ffffff`
2. **零渐变、零阴影、零圆角**：所有色块与图片容器严格纯色、直角、无阴影。
3. **「越大越细，越小越粗」反比字重阶梯**：
   - 巨字宣言（`>= 8vw` / `>= 72pt`）→ `weight 200`（ExtraLight）
   - 章节大标题（`4–7.9vw` / `38–68pt`）→ `weight 200–300`
   - 中标题（`1.8–3.9vw` / `20–36pt`）→ `weight 300–400`
   - 正文与卡片描述（`16–20px`）→ `weight 400–500`（**严禁对 16px 小字用 weight 300**）
   - 元数据/标签（`14–15px`）→ `weight 500–600`
   - **字号下限**：正文 `>= 18px`、卡片/图注 `>= 16px`、元数据 `>= 14px`。
4. **4 种互斥卡片填充**：同页内只能从 `card-ink`（黑底白字）、`card-accent`（高亮底，同组最多 1 张）、`card-fill`（浅灰底）、`card-outlined`（纯描边）中克制组合，禁止把 4 种糊在一起。
5. **几何与标题硬锁定**：
   - 顶部中文标题默认**严格左对齐贴近左上内容轴**（仅 Statement / Split 居中）；kicker 必须叠在大标题正上方，不得左右挤在一行；
   - **SVG 严禁写可见 `<text>`**，SVG 只画几何线条/圆/箭头/路径，所有文字标签用 HTML/原生文本框放在网格里；
   - 中文 2 行大标题从 `min(5.8vw, 10.2vh)` 起步，单行 9–12 字降到 `min(5.2vw, 9.2vh)`，3 行标题先精简文案；所有 `min(Xvw, Yvh)` 保持 `Y >= 1.6 × X` 防止 16:9 屏意外缩水；
   - 强调色当小字用 `--accent-ink`、当大字用 `--accent-display`，高饱和色块底上中文强调用 `font-weight:400`（不斜体），英文用 `italic + weight 300`，禁止同色压同色。

### 2. 瑞士 22 套锁定版式速查（`S01–S22`）
选定瑞士风时，每页从以下登记版式挑选，拒绝凭空拼出不伦不类的杂交页：

| 组别 | 登记版式 |
|---|---|
| **封面与宣言** | `S01` 三行编号索引封面 · `S03` 双半屏巨字宣言 · `S09` 点阵宣言 · `S10` 左巨字右要点收尾 · `S12` 宣言+底通栏墨条 |
| **时间与流程** | `S02` 纵向时间轴+底部 4 KPI · `S11` 横向时间轴 · `S14` 左 4 步+右几何闭环 · `S17` 顶部说明+中部几何系统图+底部三列 |
| **数据与指标** | `S06` 不等高 KPI 塔 · `S07` 横向条形图 · `S18` 三列递进+底巨数 · `S20` 纵向账单式巨数 · `S21` 技术规格表+三 KPI+竖线矩阵 |
| **对比与卡片** | `S04` 3×2 六格微卡 · `S05` 三层横叠块 · `S08` 双列中线对照（含地图扩展位）· `S13` 左墨块+右三卡 · `S19` 顶彩线+四列均分 |
| **图文与多图** | `S22` 顶部全宽 `21:9` 主视觉图+左上白块标题+底三列 KPI · `S15` 6×2 矩阵+底巨数（多图统一 `21:9`）· `S16` 3×2 微卡（多图统一 `21:9`） |

---

## 三、受约束的品牌主题生成（OKLCH + WCAG + APCA）

当用户提供了企业 VI 色或 Logo 主色（如 `#FF2442`、`#4D6BFE`）时，**严禁直接把原始 Hex 硬贴进整页当背景或文字色**（高饱和品牌色直接铺页极易刺眼或对比度不达标）。

直接运行本 Skill 内置的零依赖脚本（基于 OKLCH 色域映射与 WCAG + APCA 双对比度校验）：
```bash
# 杂志风（彩度收束至 <= 0.12，保持温润印刷质感）
node ~/.agents/skills/human-craft-ppt/scripts/gz-theme.mjs brand "#4D6BFE" --family magazine

# 瑞士风（保留高饱和单锚点张力，同时自动计算可读的小字 --accent-ink 与色块字色 --accent-on-text）
node ~/.agents/skills/human-craft-ppt/scripts/gz-theme.mjs brand "#4D6BFE" --family swiss
```
将输出的 `[data-theme="brand"]{...}` 语义变量直接用于 HTML 样式或提取 Hex 填入 `.pptx` 配色常量；若脚本因彩度/对比度不达标拒绝，按脚本提示改换预设色板或另取 Logo 辅色。

---

## 四、CleanShot X 风格产品截图装裱规范（`F9`）

当用户提供真实网页、App、代码、Dashboard 或旧资料截图时，**严禁默认让 AI 生图模型把截图「重画」一遍**（AI 一定会把界面文字和数据画错）。

### 1. 处理优先级
1. **程序化装裱优先**：需要保留真实 UI 细节与数据时，先按目标页面槽位比例（`21:9` / `16:10` / `16:9` / `4:3` / `1:1`）建画布，用 PIL/CSS 铺一层安静的低对比托底背景，再将原截图**等比缩放、不裁切**放入画布。
2. **仅在原图不可用时再重构**：只有超长瀑布流截图（先尝试拆成 2–3 张同高局部面板）或极窄极乱的概念草图，才用生图模型重构为概念 UI 情景图。

### 2. 七项装裱参数决策
| 参数 | 杂志风 / 温润风推荐 | 瑞士风 / 理性数据风推荐 |
|---|---|---|
| `ratio` | 跟随模板槽位（`16:10` / `4:3`） | 跟随槽位（`21:9` / `16:10`） |
| `background` | 暖纸纹理 / 极淡墨晕 / 低饱和渐变 | 极浅纯底 / 细网格 / 稀疏点阵（锚点色占 `<= 5%–8%`） |
| `padding` | `standard`（文字密集用 `spacious`） | `standard`（小图组用 `compact`） |
| `shadow` | `soft` / `editorial`（极淡） | `none`（严禁阴影） |
| `corners` | `small`（`4–8px`） | `square`（严格直角 `0px`） |
| `alignment` | 按版面重心选 `center` / 贴边对齐 | 同组多图高度、留边、缩放完全统一 |

> **托底背景红线**：截图背景只是「托底」，中心与四角必须安静、无文字、无 Logo、无边框、无强焦主体，确保裁成任意比例都不穿帮。

---

## 五、26 种无图纯原生绘形视觉语言（Drawn Visual Languages）

当用户明确要求**不放照片、不用 AI 生图**，或者本机无可用生图通道，又或者选题天然适合高辨识度的平面视觉隐喻时，绝不退化成无聊白板。吸收 `slides_maker` 的 **26 套无图视觉语言**，用 100% 原生矢量/HTML 几何与统一皮肤词汇（`card` / `rule` / `marker` / `number`）构建整套风格自洽的作品：

| 主题场景 | 推荐视觉语言 | 底面与招牌视觉部件 | 皮肤词汇（卡片 / 线条 / 标记 / 数字） |
|---|---|---|---|
| 文化、历史、工艺、茶道 | `ink` 水墨 | 宣纸微粒、淡墨山影、朱红印章、纯中文可选竖排 | hairline / hairline / circled / display |
| 发布会、宣言、强观点 | `poster` 海报大字 | 一页一饱和纯色场、超大粗黑/压缩字本身即主视觉 | filled / solid / disc-number / display |
| 儿童、社区、故事叙述 | `cutpaper` 剪纸层叠 | 多层纸艺山丘/色纸叠加与柔和纸影 | paper / solid / disc-number / display |
| 工程、架构、系统设计 | `drafting` 技术蓝图 | 制图网格、工程图框、右下角图签栏、编号引线 | outlined / dashed / circled / mono |
| 年度总结、致谢信、纪念 | `starlit` 星夜 | 深夜蓝底、星轨连线要点、微光数字焦点 | outlined / hairline / dot / display |
| 周期汇报、内刊、社区月报 | `broadsheet` 报纸头版 | 报刊刊头、多栏排版、首字下沉、细线引语 | hairline / hairline / dot / display |
| 论文答辩、实验室、学术 | `journal` 学术期刊 | 极净白底、页眉小号眉题、图号图注与边注 | hairline / hairline / dot / body |
| 季度复盘、运营、增长指标 | `tally` 账本数据 | 极细网格底、账单行、胶囊标签、巨数配占比条 | filled / solid / badge / mono |
| 课程、培训、知识讲解 | `chalkboard` 黑板 | 深绿/炭黑板面纹理、粉笔框、手绘圈号 | chalk / chalk / circled / display |
| SaaS、App、内部工具发布 | `interface` 软件界面 | 应用画布、带状态栏窗口、设置列表、对话框 | window / hairline / badge / body |
| 路线图、流程、城市/入职导览 | `wayfinding` 地铁导视 | 搪瓷底面、站牌色块、线路圆环（Roundel）、时刻表 | sign / solid / roundel / body |
| 自然、生态、田野调查 | `herbarium` 植物标本 | 档案纸、双层发丝框、纸胶带贴标、标本标签 | paper / hairline / circled / display |
| 跨境、全球团队、物流旅行 | `airmail` 航空信 | 红蓝斜纹信封边、邮票数字、邮戳与地址签 | paper / dashed / badge / display |
| 音乐、播客、创意周年 | `vinyl` 黑胶唱片 | 唱片封套、同心纹路黑胶盘、曲目清单 | filled / hairline / disc-number / display |
| 定价、预算、成本拆解、零售 | `receipt` 热敏小票 | 锯齿撕裂边、虚线分隔、明细行、总计巨数与条码 | paper / dashed / dot / mono |
| 故事化叙事、用户旅程 | `comic` 漫画分镜 | 粗黑分镜框、网点（Ben-Day dots）、对白气泡 | outlined / solid / badge / display |
| 游戏、黑客松、青年活动 | `pixel` 8-Bit 像素 | 像素边框、生命值/金币 HUD、RPG 对话框 | filled / solid / badge / display |
| 模块化产品、STEM、团队协作 | `bricks` 积木模块 | 颗粒底板、2.5D 积木块对应每个模块 | filled / solid / badge / display |
| 策略推进、入职闯关 | `boardgame` 桌游棋盘 | 彩色格子环、路径棋子、事件卡牌 | paper / solid / badge / display |
| 硬件、IoT、AI 基础设施 | `circuit` 电路板 | 阻焊绿/深蓝板底、避字走线、芯片引脚、金手指 | outlined / solid / roundel / display |
| 地理、户外、战略地形 | `topo` 等高线地图 | 测绘纸、避字断开的等高线、路径点与登顶路线 | outlined / hairline / circled / body |
| 竞赛、销售冲刺、排行榜 | `scoreboard` 赛场记分牌 | 球场泛光暗底、白线、球衣号、LED 记分栏 | filled / solid / badge / display |
| 科普、框架分类学、体系课 | `periodic` 元素周期表 | 实验室白底、按类分色的元素方格与图例砖 | outlined / hairline / badge / display |
| 美食、教程、操作指南 | `recipe` 食谱索引卡 | 格纹桌布底、横线卡片、和纸胶带、清单与计时器 | paper / solid / circled / display |
| 文化遗产、艺术史、庆典 | `stainedglass` 教堂彩窗 | 石灰岩底、铅条几何尖拱与玫瑰窗（字只在净区） | outlined / solid / roundel / display |
| 排期、周年大事记、习惯打卡 | `calendar` 撕页日历 | 装订环、撕纸齿痕、巨型日期数字 | hairline / hairline / dot / display |

**两条原生绘形铁律**：
1. **图表随视觉语言自动换肤**：折线图、柱图、漏斗、时间轴、表格、矩阵等数据组件必须自动继承当前语言的底色、墨色、线条风格与数字字族，绝不贴一张默认 Excel 蓝灰图表上去。
2. **中文字句语义断行**：大标题与金句优先在标点/语义子句处换行，严禁末行孤悬 1 个中文字符或 1 个标点（避头尾）；非纯中/日文（含英文数字）绝不强行竖排。

---

## 六、交互式单文件 HTML 演示与实测溢出修正阶梯

当用户要求交付**可直接在浏览器全屏演讲的交互式 HTML 演示文稿**（或要求同时交付 `.pptx` + 交互 HTML 双版本）时，遵守以下规格：

1. **演示运行时标配功能**：
   - 键盘 `← / → / Space / Home / End` 与触屏/滚轮翻页，底部极简进度点（主内容距底部导航至少留 `3vh` 安全区）；
   - **`P` 演讲者模式**：左栏上下严格 `16:9` 预览（当前页+下一页）+ 右栏按稳定 `data-slide-id` 绑定的讲稿备注；底部计时（总时长/本页时长/排练记录）；`postMessage` 同步观众屏并带激光笔/圈选/黑屏/白屏；
   - **`B` 静态低功耗模式**：一键暂停所有 WebGL / ASCII canvas 的 `requestAnimationFrame` 循环，确保老电脑或投影录制不卡顿；
   - **语义入场动效（Motion One）**：按页面类型标记 `data-animate`（`cascade` 默认级联、`hero` 仪式感缓入、`quote` 逐句揭示、`directional` 左右对切进场、`pipeline` 手动逐步点亮），且具备 JS 失败时 `opacity: 1` 全可读兜底。
2. **实测溢出修正阶梯（先量 px 再改，禁止盲删内容）**：
   - 超出 `1 – 40px`：只微调 1 个 `gap` / `padding` 或小幅上移内容组，**严禁删内容**；
   - 超出 `40 – 90px`：局部收紧间距或略微压低一个辅助模块高度，优先保留全部内容；
   - 超出 `90 – 160px`：轻微降一档大标题字号或压缩一段冗长正文，再评估拆页；
   - 超出 `160px+`：切换更高容量版式、合并冗余模块或拆成两页；
   - 修完务必反查底部空白，防止从「略微溢出」矫枉过正修成「底部大空洞」。
