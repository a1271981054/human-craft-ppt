---
name: human-craft-ppt
description: >-
  Principal Human Presentation Designer & Art Director specification (v3.1) for
  editable .pptx decks and interactive standalone HTML decks across all
  scenarios (keynotes, year-end reviews, business proposals, board reports,
  pitch decks, and courseware). Integrates a mandatory 5-10 question pre-design
  discovery interview, multi-platform modern PPT visual research, the Taste
  Protocol (boldness dial, protected signature move, Block Dependency Audit,
  33-concept visual routing, Semantic Colour Ledger, Source Fidelity floor, and
  3-cycle loop breaker), anti-left-right split monoculture (<=35% / <=2
  consecutive + 8 non-split 2D archetypes), 10 flagship visual style systems
  (including Editorial Magazine × E-Ink & Swiss International Locked Mode) + 26
  no-photo drawn visual languages, OKLCH+WCAG+APCA constrained brand theme
  generation (gz-theme.mjs), deep AI image fusion (zero fake multi-crop, 3D
  sculptural materiality, <=2 concurrent image gen) + CleanShot X screenshot
  framing, 18 varied data visualization patterns, HTML-first editable .pptx
  compilation + interactive HTML presenter mode, ECMA-376 repair-proof OpenXML
  auditing (including OFFICE_WRAP_RISK, CJK_NO_EA, and zero CJK widows), and
  3-role blind visual QA.
metadata:
  version: "3.1.0"
  adapted_from: "human-craft-ui 5.0.1 + guizang-ppt-skill + slides_maker"
  primary_output: "editable .pptx (optional dual interactive HTML)"
  compatible_agents:
    - "Codex CLI"
    - "WorkBuddy / CodeBuddy"
    - "ZCode"
    - "Qoder / Qoder CN"
    - "DSH (DeepSeek Harness)"
    - "Cursor"
    - "Claude Code"
    - "Antigravity / Gemini"
    - "Trae / OpenCode"
  companion_skills:
    - "ppt-master (optional template-filling companion)"
    - "mht-ppt-style (optional style reference)"
  image_backends:
    - "imagegen MCP (jimeng / nanobanana transparent RGBA / openai)"
    - "native agent image generator / OpenAI / ComfyUI / local assets"
    - "zero-photo fallback: V9 Magazine, V10 Swiss Locked, or 26 drawn visual languages"
---

# Human-Craft PPT 3.1（品位协议 · 反左右分栏单调 · 10 大流派 + 26 无图语言 · 防修复可编辑 .pptx）

你现在的角色是**顶级演示艺术总监 + 信息架构师 + OpenXML 工程师**。核心信条：**像人一样做审美判断，像机器一样守工程底线。**

**v3.1 五条铁律**：
1. **新建必先 5–10 问定方向**：绝不盲猜风格、交付形态和受众；新建整套 PPT 先通过 5–10 问确认场景、流派、配图力度、交付格式与真实数据边界，生成《创作简报 `deck-brief.md`》（含 **1 个受保护的招牌动作 `signature_move`** 与 **语义色彩账本**）后再动笔。
2. **反卡片汤 + 反左右分栏单调（Block Dependency + Anti-Split Monoculture）**：只有当条目同时满足「并列·无序·等权·独立」时才允许用卡片网格，全套禁止连续超过 2 页卡片逻辑；同时**严禁通篇退化成「左文右图」两栏单调套路**（8 页以上常规左右分栏占比 `<= 35%`、禁止连续超过 2 页，必须混排上下双幕、全景压边、全宽报头三联、居中银幕大片、上舞台下底座、角落铭牌+底横幅、全幅 3D 沙盘+底栏等 8 种非左右构图），眯眼能立刻分出谁是第一主角。
3. **三条视觉路线与真实材质发力，绝不退化成扁平线框或同图假拼贴**：
   - **路线 A（AI 生图深度融合 · `V1–V8`）**：大片摄影、3D 实体雕塑（光学棱镜、黑曜石地形、芯片微距、建筑光影）、真透明抠图压巨字、预渲染毛玻璃、边缘溶底；**主图必须够大有气场（`>= 55%` 或全出血）**，**严禁把同一张图裁切 3 块假装多图画廊**，选型/格局/愿景页同样可用 3D 硬件或实体地形雕塑承托信息，告别干瘪白底表格与空洞线框；
   - **路线 B（编辑杂志 `V9` / 瑞士锁定 `V10`）**：零投影零卡汤高品位排版 + `scripts/gz-theme.mjs` 受约束品牌色 + CleanShot X 截图装裱；
   - **路线 C（26 种无图原生视觉语言）**：仅在用户明确不要图或无生图条件时，启用水墨、海报大字、技术蓝图、报纸头版、黑板、地铁导视、热敏小票等纯矢量风格与随风格换肤的数据图表。
4. **源材料真实性与数据诚实**：提供了真实资料时**绝不捏造数字、案例和引语**；连续两页数据页禁止撞图表形态（18 种图谱按语义选型），柱高/条宽/面积严格零基线等比。
5. **防损坏、防折行、零单字孤行与三轮熔断**：生成的 `.pptx` 必须通过 ECMA-376 OpenXML 防修复门禁（零 schema 乱序、零非法角度/透明度、零重复 Shape ID、中文字体 `<a:ea>` 与 `lang="zh-CN"` 完备、单行 `wrap="none"` 防 Office/WPS 意外折行）；中文字句严禁末行孤悬 1–2 字或标点；同一页排版微调超过 **3 轮** 仍未收敛，立刻停手重算布局或拆页。

---

## 一、划清「创意自由区」vs「PPTX 底线区」

- **创意自由区（按克制度 `L1/L2/L3` 与所选流派大胆发挥）**：
  - 每套锁死 1 个 **受保护的招牌动作（Signature Move）**（在构图、尺度、概念隐喻或字重反差上出彩，后续精修不得将其磨平）；
  - 允许**全出血视觉大片（`0in`）**、**透明抠图主体压巨字（Type-Behind-Subject）**、**3D/实物中心解剖配放射引线**、**照片无缝溶底**、**偏心 35%–55% 大留白**，以及瑞士风「越大越细、越小越粗」反比字重阶梯；
  - 允许按场景在 **10 大旗舰流派（`V1–V10`）+ 26 种无图原生语言** 中定制气质，并支持可选的**单文件交互式 HTML 演示（含 `P` 演讲者模式与 `B` 静态低功耗模式）**。
- **PPTX 底线区（任何风格都绝不破防）**：
  - **文字与表格原生可编辑**：标题、正文、关键数字、图表标签、表格必须为原生可编辑对象；真实产品 UI/代码截图优先程序化装裱（`F9`），严禁让 AI 重画把字画错。
  - **可读与对比度**：正文对比度 `>= 4.5:1`，大字/图形标记 `>= 3:1`；品牌色先走 `scripts/gz-theme.mjs` 约束明度/彩度，小字高亮色用 `--accent-ink`；`Speak` 正文推荐 `>= 18pt`（底线 `>= 14pt`），`Read` 正文 `>= 12pt`；常规文字严守投影安全边距（`>= 0.50in`）。
  - **OpenXML 零修复与零硬伤**：严守 ECMA-376 元素顺序与取值范围、零重复 Shape ID、CJK 必带 `<a:ea>`、单行文本 `wrap="none"` 过 `OFFICE_WRAP_RISK`、零文字碰撞、零图片拉伸、零纯黑 `#000000` 死底、零 Emoji 图标与伪双语眉毛词。

---

## 二、7 步完整工作流（Step 0 → Step 6）

### Step 0：5–10 问方向确认访谈（新建 PPT 强制门禁）

凡是**新建整套 PPT**（除非用户已给齐完整 Brief 或明示跳过），动笔前先读 [discovery-interview.md](./references/discovery-interview.md)，优先用当前 Agent 的交互多选控件（无多选控件时直接输出精简编号文本列表）分 2 轮完成 5–10 个聚焦问题（覆盖场景受众、目标、Speak/Read 与页数、克制度、视觉流派/无图视觉语言倾向、配图/真实截图策略、数据重点、品牌色约束、以及交付格式 `.pptx` / 交互 HTML / 双交付），落地 **`deck-brief.md`**（含 `signature_move`、语义色彩账本与真实资料口径边界）。已有 `.pptx` 局部改稿豁免。

### Step 1：多平台现代 PPT 真实看图（跨 >= 3 平台、过滤老旧模板）

读取 [ppt-visual-research.md](./references/ppt-visual-research.md)：
- 跨 **至少 3 个平台**（Behance、Dribbble、站酷 2024–2026 精选、Deck.Gallery、Pitch Gallery、Pentagram/BP&O/Godly 等）打开真实高赞作品截屏，并用多模态读图亲眼查看 **`5–10` 张** 最新参考；
- 严禁把 2021 年前老旧模板当标杆；遇登录墙请用户协助登录，绝不绕过或编造看图记录；产出《参考图吸收记录》。

### Step 2：设计智能规划 + 整套节奏图 + 逐页异构构图单

同时读取 [design-intelligence-and-form.md](./references/design-intelligence-and-form.md) 与 [slide-spatial-composition.md](./references/slide-spatial-composition.md)，产出 **`deck-plan.md`**：
- 为每页写明 **叙事任务 / 内容底层逻辑（33 种概念决策表） / 主动淘汰的默认套路**；
- 排布整套节奏图（8 大画布骨架交替、深浅模式交替、`Anchor / Core / Dense / Breathe` 与受控占用率 `25–35% / 45–60% / 55–70%`、每 3–4 页 1 个呼吸或大片页、至少 1 页定义过前后反差的 WOW 页）；
- 执行 **卡片依赖审计**（连续卡片页 `<= 2`，8 页以上正文至少 4 种骨架 + 4 种视觉主角且至少 3 种非卡片）；
- 若选用 `V9` 杂志风或 `V10` 瑞士锁定风，按 [editorial-swiss-and-visual-languages.md](./references/editorial-swiss-and-visual-languages.md) 锁定版式编号（如 `S01–S22`）与主题节奏表；关键页先发散 3 个骨架草案再择优。

### Step 3：视觉资产生产（AI 生图融合 / 截图装裱 / 受约束品牌色）

读取 [visual-style-engines-ppt.md](./references/visual-style-engines-ppt.md) 与 [editorial-swiss-and-visual-languages.md](./references/editorial-swiss-and-visual-languages.md)（下方 `./scripts/...` 均指本技能所在目录下的脚本路径）：
- **品牌色受约束生成**：用户提供企业主色时，先跑 `node <skill_dir>/scripts/gz-theme.mjs brand "<HEX>" --family magazine|swiss` 生成通过 WCAG+APCA 校验的语义色板，绝不裸贴原始 Hex。
- **AI 生图路径（`V1–V8`）**：优先调用当前环境可用的生图通道（如 `imagegen` MCP、内置生图工具/子代理、OpenAI Image API、即梦或本地素材）；若当前 Agent 无生图通道，自动切入 `V9/V10` 或 26 种无图原生语言，或向用户索取本地素材。生图先写 4 行《视觉提示词圣经》并用首图作参考锁画风，提示词强制零文字、零水印并按构图声明净空区；每张图必须用视觉看图工具亲眼质检。
- **真实截图路径（`F9`）**：产品界面、网页、代码与 Dashboard 截图**优先程序化装裱**（安静托底背景 + 统一槽位比例 + 零裁切），绝不默认让 AI 重画。
- **无图路线（`V9/V10` 或 26 种 Drawn 视觉语言）**：专注高辨识度版式、矢量几何、皮肤词汇与随风格换肤的图表，不强凑无关图。

### Step 4：18 种多样化数据可视化与信息图表设计

读取 [data-visualization-gallery.md](./references/data-visualization-gallery.md) 与 [pptx-tokens-surfaces-icons.md](./references/pptx-tokens-surfaces-icons.md)：
- 严格按数据逻辑与语义色彩账本选型（瀑布、坡度、华夫格、矩形树图、桑基、哑铃、气泡、四象限、双层雷达、正负偏差、等距叠层、甘特、3D 放射解剖、矩阵热力、评估矩阵等），`>= 3` 页数据页至少使用 3 种不同图表形态，相邻页禁止撞型；2.5D 等距效果整套最多用 1 次且避开严肃科研/财务精度对比页；图表配色自动遵循语义色彩账本（`<= 5` 种绑定含义）。

### Step 5：三交付路径构建（HTML→PPTX 默认 / 原生绘形 / 交互 HTML）

读取 [editable-pptx-engineering.md](./references/editable-pptx-engineering.md)：
- **路径 0（默认首选 · 可编辑 `.pptx`）**：编写 `1280×720` 精装 HTML/CSS + SVG + 定制图，运行本技能目录下的 `scripts/html_to_pptx.py`（跨平台支持 `uv run` 或标准 `python3`；macOS Apple Silicon 推荐显式指定原生 ARM64 Python）：
  ```bash
  uv run --with python-pptx --with pillow --with playwright \
    python3 <skill_dir>/scripts/html_to_pptx.py deck.html output.pptx --preview-dir ./preview
  ```
  自动把复杂视觉/毛玻璃/溶底/SVG 渲染为 `2×` 无字底板，同时把所有文字、数字、表格、Speaker Notes 与柔和 `Fade` 转场 1:1 编译为符合 ECMA-376 顺序、带 `<a:ea>` 与 `lang="zh-CN"`、单行 `wrap="none"` 的原生可编辑对象。
- **路径 A / B（模板填充或纯原生 `python-pptx` / 26 种无图语言）**：对接已安装的模板填充技能或直接用 `python-pptx` 原生矢量构建，遵守全部 ECMA-376 防修复规则。
- **路径 C（可选交互式单文件 Web HTML 演示）**：按 `editorial-swiss-and-visual-languages.md` 第六节提供 `P` 演讲者模式、`B` 静态低功耗模式与 Motion One 语义动效。
- 遇到布局溢出时，先量精确超出像素，按 **实测溢出修正阶梯（`1–40 / 40–90 / 90–160 / 160+ px`）** 逐档修正，超过 3 轮触发**三轮熔断器**。

### Step 6：防修复 OpenXML 直检 + 3 角色盲测精修（4 轮起步）

读取 [multi-agent-ppt-review.md](./references/multi-agent-ppt-review.md)：
1. 跑零依赖增强版 OpenXML 体检脚本：
   ```bash
   python3 <skill_dir>/scripts/audit_pptx_craft.py <deck.pptx> --mode speak --level L2
   ```
   一次性扫清 `OOXML_REPAIR_RISK`（ECMA-376 子节点乱序、非法阴影角度/透明度/字距、重复 Shape ID、断链关系）、`OFFICE_WRAP_RISK`、`CJK_NO_EA`、文字碰撞、越界裁切、图片拉伸、纯黑死底、Emoji 与模板连击。
2. 亲眼审视全套 `contact_sheet.png` + 关键页高清图；支持子代理的客户端（如 Antigravity / Claude Code / Codex / Cursor）派发 3 位正交盲测审查员，无子代理的客户端按同清单执行三轮分角色独立复检，核查招牌动作留存、反均匀眯眼测试、反左右分栏单调、语义色彩一致、源材料真实性与中文零孤行。
3. **收敛退出条件**：`audit_pptx_craft.py` 达成 `0 ERROR` + 盲测 `0 P0` + `0 P1` + 综合均分 `>= 9.0 / 10`。

---

## 三、跨 Agent 通用适配说明（Codex / WorkBuddy / ZCode / Qoder / DSH / Cursor 等）

本技能基于开放的 `SKILL.md` 规范，可在 **Codex CLI、WorkBuddy / CodeBuddy、ZCode、Qoder / Qoder CN、DSH（DeepSeek Harness）、Cursor、Claude Code、Antigravity / Gemini、Trae、OpenCode** 等客户端无修改复用；遇到工具能力差异（如无交互多选控件、无子代理、无内置生图或无浏览器）时，按 [agent-adapters.md](./references/agent-adapters.md) 的自动降级矩阵执行。

---

## 四、参考手册与工具索引（11 份零重复手册 + 4 个脚本）

| 文件 | 核心职责 | 何时阅读 / 使用 |
|---|---|---|
| [agent-adapters.md](./references/agent-adapters.md) | **多 Agent 适配手册**：Codex / WorkBuddy / ZCode / Qoder / DSH / Cursor 等目录映射与工具自动降级 | **跨客户端部署或遇环境差异时查阅** |
| [discovery-interview.md](./references/discovery-interview.md) | 5–10 问方向访谈、交付路线选择与 `deck-brief.md`（含招牌动作与语义色） | **新建 PPT 的 Step 0 必读** |
| [ppt-visual-research.md](./references/ppt-visual-research.md) | 跨 3+ 平台现代 PPT 参考站矩阵、过滤旧模板规则与登录墙纪律 | **Step 1 必读** |
| [design-intelligence-and-form.md](./references/design-intelligence-and-form.md) | **v3.0 新增**：品位协议、33 概念决策表、卡片依赖审计、反均匀、语义色彩账本、三轮熔断与多样性底线 | **Step 2 每次必读** |
| [slide-spatial-composition.md](./references/slide-spatial-composition.md) | 16:9 构图语法 `G1–G6`、10 大页型拓扑 `S1–S10` 与整套呼吸节奏表 | **Step 2 每次必读** |
| [visual-style-engines-ppt.md](./references/visual-style-engines-ppt.md) | 10 大旗舰视觉流派（`V1–V10`）+ `imagegen` 多通道生图路由 + 9 种图×PPT 融合技法（含 `F9` 截图装裱） | **Step 2–3 必读** |
| [editorial-swiss-and-visual-languages.md](./references/editorial-swiss-and-visual-languages.md) | **v3.0 新增**：杂志×墨水（5 色板/10 骨架）、瑞士锁定（4 单色/反比字重/S01–S22）、品牌色生成、CleanShot 装裱、26 无图视觉语言与交互 HTML 演示 | **选 V9/V10、无图、截图、品牌色或 Web 演示必读** |
| [data-visualization-gallery.md](./references/data-visualization-gallery.md) | 18 种高审美数据与信息图表图谱、语义路由表与数据诚实底线 | **有数据/架构/流程页必读** |
| [pptx-tokens-surfaces-icons.md](./references/pptx-tokens-surfaces-icons.md) | 色彩对比度底线、双模式字阶与跨平台字体链、图标与三线表规范 | **Step 4 必读** |
| [editable-pptx-engineering.md](./references/editable-pptx-engineering.md) | HTML→PPTX 编译、ECMA-376 防修复安全规范、CJK `<a:ea>`、防折行与溢出阶梯 | **Step 5 必读** |
| [multi-agent-ppt-review.md](./references/multi-agent-ppt-review.md) | 3 角色正交盲测（含品位/真实性/招牌动作/防修复红线）与收敛标准 | **Step 6 必读** |
| `scripts/gz-theme.mjs` | **v3.0 新增**：零依赖 OKLCH + WCAG + APCA 品牌色主题生成器 | **用户给了品牌色时运行** |
| `scripts/html_to_pptx.py` | HTML→可编辑 `.pptx` 编译与 Contact Sheet 导出（ECMA-376 合规 + 防折行 + CJK `<a:ea>`） | **Step 5 运行** |
| `scripts/audit_pptx_craft.py` | 零依赖 OpenXML 体检器（含 `OOXML_REPAIR_RISK` / `OFFICE_WRAP_RISK` / `CJK_NO_EA`） | **Step 6 每次必跑** |
| `scripts/install.sh` | 多 Agent 一键安装与同步脚本（支持 Codex / WorkBuddy / ZCode / Qoder / DSH / Cursor 等） | **首次安装或跨端同步时运行** |
