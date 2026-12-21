# 可编辑 .pptx 工程标准与双路径构建（Editable PPTX Engineering）

设计稿再惊艳，如果交给用户打开 `.pptx` 发现全是死图、字号乱飞、动画抽搐或者一改字就散架，依然是不合格的商业交付。本手册锁定 **可编辑 `.pptx`** 的工程红线、效果降级方案与本地工具路由。

---

## 一、核心原则：可编辑层 vs 视觉图片层严格分离

| 元素类型 | 必须放在哪一层 | 理由 |
|---|---|---|
| 标题、副标、正文、关键数字、引述、页码、出处 | **原生 Textbox / Shape** | 老板和客户双击就能改字、换数据、调字号 |
| 柱状图、折线图、饼图、散点图、数据对比表 | **原生 Chart / Table**（复杂创意图表可用原生矢量形状拼装） | 数据变更时直接改表即可更新，矢量无限清晰 |
| 分割线、色块底面、徽章、流程箭头、圆环/弧线 | **原生 Vector Shape** | 可随时一键换主题色，文件体积小 |
| 摄影底图、透明抠图主体、5 大艺术引擎插画 | **Picture 图片层** | 承载光影、材质、颗粒与复杂细节 |
| 复杂毛玻璃效果下的局部背景 | **预渲染局部虚化图 + 顶层原生半透明矩形** | 绕开 PowerPoint 不支持 CSS `backdrop-filter` 的缺陷，同时顶层文字依然 100% 可编辑 |

**严禁**：把整页含正文文字的 UI/海报截图直接塞进 `.pptx` 当作一页 PPT 交付。

---

## 二、PowerPoint 弱支持特性安全降级表

不要按网页 CSS 思维硬写 `.pptx` 效果：

| 想要的效果 | 常见翻车写法 | 安全可编辑替代方案 |
|---|---|---|
| **毛玻璃浮卡** | 指望半透明白矩形自动模糊背后照片 | 用 Python/PIL 预裁对应坐标的背景区域做 `GaussianBlur`，垫在卡片底下，再盖一层 `alpha 72%–88%` 的原生白/深矩形 + 极细浅高光边，文字放最上层 |
| **大字压在实景图上** | 直接把白字放在亮暗不均的照片上 | 在图片与文字之间加一层**原生渐变遮罩矩形**（例如 `#0E111B` 透明度从 `78%` 到 `0%`） |
| **柔和弥散阴影** | 用默认生硬灰黑阴影（黑、距离远、模糊小） | 使用大模糊半径、极低不透明度（`alpha 6%–12%`）、极小偏移的原生阴影，或直接去掉阴影改用明度差分层 |
| **特殊艺术字标题** | 把全文用电脑上没有的冷门字体排版 | 正文一律使用跨平台安全字体链；如果封面只有 2–6 个字必须用定制艺术字体，仅把这几个装饰字转为透明 PNG/SVG 视觉主图，同时在 Notes 或备用页留文字版 |
| **不规则蒙版/溶边** | 期待任意 CSS `mask-image` 或 `clip-path` | 使用 PowerPoint 预设形状图片填充（圆角、椭圆、平行四边形等），或在导入前用 PIL 预先做好透明边缘/渐隐 Alpha PNG |
| **大字/数字单行防折行（Office/WPS/Keynote 字体度量差）** | HTML 中不写 `width`（shrink-to-fit）再叠负 `letter-spacing`（如 `2026` 96px），Chrome 看着一行，转进 PowerPoint/WPS 后字宽多出 8%–14% 直接把末字折到第二行撞上标题 | ① HTML 中所有单行大数字、标题、角标必须给足显式 `width`（留 15%+ 余量）；② `html_to_pptx.py` 对视觉单行文本自动设置 `tf.word_wrap = False`（`wrap="none"`）+ 按对齐方向扩宽余量 + 传递 `spc` 字距；③ `audit_pptx_craft.py` 自动扫描 `OFFICE_WRAP_RISK` 阻断过窄单行框 |
| **SVG 图标兼容性** | 塞入带 `<filter>`/`<mask>`/复杂 CSS class 的 SVG | 导出为干净内联属性的单色/双色扁平 SVG，或直接渲染为 `>= 4×` 高清透明 PNG（如 `256×256`）避免旧版 Office 渲染异常 |
| **PowerPoint「发现部分内容存在问题，是否尝试修复」报错** | 手写 XML 子元素乱序、负阴影角度（`dir="-5400000"`）、越界 `alpha`/`spc`、或同页出现重复 `p:cNvPr id`（LibreOffice 不报错但 PowerPoint 会直接删除元素） | 严守下方「ECMA-376 OpenXML 防修复铁律」，并确保过 `audit_pptx_craft.py` 的 `OOXML_REPAIR_RISK` 与 `DUPLICATE_SHAPE_ID` 零报错 |
| **中文豆腐块与避头尾失效（`CJK_NO_EA`）** | 只设 `<a:latin>` 没设 `<a:ea typeface="..."/>` 与 `lang="zh-CN"`，PowerPoint 不启用中文避头尾导致行首孤悬句号/逗号 | 凡含中文文本的 run 必须同时写入 `<a:ea>` 与 `lang="zh-CN"`（`html_to_pptx.py` 已自动写入，`audit_pptx_craft.py` 强制核查） |

### ECMA-376 OpenXML 防修复铁律（源自 `slides_maker` 实测教训）
1. **子节点顺序严守规范**：
   - `a:spPr`：`xfrm → custGeom/prstGeom → noFill/solidFill/gradFill/blipFill/pattFill/grpFill → ln → effectLst → extLst`
   - `a:rPr` / `a:defRPr`：`ln → solidFill/... → effectLst → latin → ea → cs → sym → hlinkClick → extLst`
   - `a:tcPr`（表格单元格）：`lnL → lnR → lnT → lnB → noFill/solidFill/...`（先画边框，再设填充！）
2. **数值取值严守无符号/合法区间**：
   - `outerShdw / innerShdw / prstShdw / reflection / lin` 上的 `dir` / `ang` / `fadeDir` 必须在 **`0 .. 21599999`**（禁止负数！）；
   - `blurRad / dist / rad` 必须 `>= 0`；
   - 渐变停点 `gs@pos` 与透明度 `alpha@val` 必须在 **`0 .. 100000`**；
   - 字距 `spc` 必须在 **`-400000 .. 400000`**；
3. **同页 Shape ID 唯一且关系无断链**：同一张 slide 内所有 `p:cNvPr@id` 不得重复；所有 `.rels` 引用的媒体/备注部件必须真实存在于压缩包内。

---

## 三、动画、转场与 Speaker Notes 节拍

1. **转场纪律**：
   - 全套统一 1–2 种克制转场：**平滑切换（Morph）**用于同构页之间的视觉演进（如元素位移放大），**淡出（Fade, 0.3–0.5s）**用于章节切换；
   - 严禁棋盘、百叶窗、折纸、飞旋、弹跳等干扰注意力的转场。
2. **页内动画纪律（`Speak` 模式尤其关键）**：
   - 一页有多条要点或对照步骤时，按演讲逻辑做轻柔「出现 / 淡入」（`<= 0.35s`），让观众视线紧跟讲述；
   - 装饰背景和页眉页脚不加动画；`Read` 阅读型文档默认少加或不加动画，以免对方翻阅时要疯狂点击鼠标。
3. **Speaker Notes（演讲者备注）承接减法**：
   - `Speak` 模式下每砍掉一段正文，就把**完整口述逻辑、数据统计口径、潜在 Q&A 备答和翻页过渡句**写进对应幻灯片的 `Speaker Notes`。
   - 理想状态：看画面 3 秒抓核心，读 Notes 立刻能上台讲。

---

## 四、本地四构建路径路由（强烈推荐路径 0：HTML 先精修再转 PPTX）

### 路径 0（默认首选 · 颜值上限最高 + 100% 文字可编辑）
先写一份 `1280 × 720`（`96 dpi` 下 `1px = 0.75pt`，比例完美对应 `13.333 × 7.5 in`）的精装 HTML/CSS 幻灯片，用 Playwright + Chrome **渲染高清真图 + Contact Sheet 缩略图拼图**，经多轮看图与 3 角色盲测调到惊艳后，再用自带的零误差转换器编译为可编辑 `.pptx`：
```bash
uv run --python /opt/homebrew/bin/python3 --with python-pptx --with pillow --with playwright \
  python3 ~/.agents/skills/human-craft-ppt/scripts/html_to_pptx.py deck.html output.pptx --preview-dir ./preview
```
> **macOS Apple Silicon 环境防坑**：若本机存在 Rosetta x86_64 Conda Python，无 `--python /opt/homebrew/bin/python3` 可能导致 Chrome 进程卡死；同时避免直接让无头 Chrome 从受 TCC 保护的 `~/Documents` 写 `--screenshot`，必要时输出到 `/tmp` 再复制或通过 Playwright 内存截图。

工作原理：
- 临时隐藏文字和 `<table>`，截取 `2×`（`2560×1440`）无字底板（完美保留 CSS 渐变、阴影、毛玻璃、精细 SVG、圆弧与摄影图层）；
- 通过 `getBoundingClientRect()` 与 `getComputedStyle()` 把所有标题、正文、数字、内联高亮与原生表格 1:1 放回顶层 PowerPoint 原生可编辑对象，严格按 ECMA-376 顺序写入 `<a:ea>`、`lang="zh-CN"`、`tcPr` 边框/填充、`data-notes` 演讲者备注与柔和 `Fade` 转场；对单行文本自动检测视觉行数并写入 `wrap="none"`，防止跨端字体度量差异导致单行大字在 PowerPoint / WPS / Keynote 中意外折行。
- **实测溢出修正阶梯**：微调布局时先量真实溢出像素（`1–40px` 仅微调 1 个 gap/padding 不删字；`40–90px` 局部收紧模块高度；`90–160px` 降一档标题或压正文；`160px+` 换更高容量骨架或拆页）；同一页连续微调 **3 轮**仍未干净收敛时触发**三轮熔断器**，直接重推导布局。
- **重要提醒**：`--preview-dir` 导出的 PNG 是 Chrome 渲染的 HTML 视觉稿，不能完全替代 PowerPoint / Keynote / WPS 的实机核验；务必跑通 `audit_pptx_craft.py` 的 `OOXML_REPAIR_RISK` + `OFFICE_WRAP_RISK` + `CJK_NO_EA` 体检。

### 路径 A（模板填充 / 已有 .pptx 美化 / ppt-master 全案）
衔接你本地已安装的 **`ppt-master`**（`~/.codex/skills/ppt-master`，v6.7.3）：
1. 按 `ppt-master/SKILL.md` 的强制顺序先读取其入口并执行 `attribution_guard.py`（若非零退出立即停止，绝不绕过）。
2. 将本 Skill 产出的 **《参考图吸收记录》 + `style-lock.md`（档位/模式/色板/字体） + `deck-plan.md`（整套节奏表 + 逐页 `G1–G6` / `S1–S10` 构图指令）** 作为上游设计与审美规格传入 `ppt-master` 对应路由（Generate / Beautify / Create Template / Edit Native）。
3. 导出 `.pptx` 后，回到本 Skill 的 Step 6 执行 `audit_pptx_craft.py` + 3 角色盲测精修。

### 路径 B（轻量快出 / 精确代码控制 / 自定义数据表）
使用 **`python-pptx`** 直接编写构建脚本：
1. 开工前先检查 `python3 -c "import pptx"` 是否可用；若未安装，向用户说明可执行 `pip install python-pptx pillow` 安装，或直接切换路径 A。
2. 明确固定画布为 16:9（`13.333 × 7.5 in`，即 `12192000 × 6858000 EMU`），集中管理颜色、字体、安全边距与字阶常量（禁止魔数散落）。
3. 图片插入前先用 PIL 读取真实像素尺寸并按目标槽位**等比裁切**（杜绝拉伸变形），复杂图表用 `python-pptx` 原生 `add_chart()` 或矢量形状精确绘制，每页写入 `slide.notes_slide.notes_text_frame.text`。
4. 构建完成后同样走 Step 6 验收（26 种无图原生绘形视觉语言亦优先走本路径或路径 0）。

### 路径 C（可选 · 单文件交互式 Web HTML 演示）
当用户希望直接在浏览器全屏放映或需要 `.pptx` + 交互网页双交付时，按 [editorial-swiss-and-visual-languages.md](./editorial-swiss-and-visual-languages.md) 第六节构建单文件 HTML，标配键盘/触屏翻页、`P` 演讲者模式（16:9 双预览 + 备注同步 + 激光笔 + 排练计时）、`B` 静态低功耗模式与 Motion One 语义入场动效。

---

## 五、预览图导出方案（用于多 Agent 盲测看真图）

按当前机器可用工具优先级尝试：
1. LibreOffice + Poppler（推荐自动化）：`soffice --headless --convert-to pdf deck.pptx` → `pdftoppm -png -r 150 deck.pdf slide`
2. macOS 本机 Keynote / PowerPoint 导出 PDF 或 PNG（需用户侧支持或 AppleScript 导出）
3. **无渲染器时严禁假装看过真图**：诚实告知当前环境未检测到 `soffice` / `pdftoppm`，先运行零依赖 `audit_pptx_craft.py` 完成 OpenXML 硬指标体检，同时请用户用 PowerPoint/Keynote/WPS 导出几张关键页截图贴回来，再执行视觉盲测。
