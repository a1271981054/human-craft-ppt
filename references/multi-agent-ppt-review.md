# 多 Agent 盲测复核与 4–6 轮验收协议（Multi-Agent PPT QA Loop）

单独一个 Agent 生成完 `.pptx` 又自己评审，极容易因为记得设计意图而自动脑补合理性，漏看字体太小、页面像模板、相邻页重复、文字压边等问题。

本手册定义 **自动化 OpenXML 直检 + 3 位正交盲测审查员** 的验收闭环。

---

## 一、三大正交盲测角色（上下文隔离 + 只看真图）

向审查子代理只投喂：**渲染后的逐页 PNG 截图路径 + 一句受众与档位定位**（如「面向投资人的 AI 产品 A 轮融资 BP，L2 编辑杂志，Speak 演讲型」），**绝不附带作者长篇设计辩解或源码**。

| 审查员角色 | 核心视角 | 必查清单与一票否决红线 |
|---|---|---|
| **① 创意与版式总监** (`Deck Art Director`) | 对标 Behance / Dribbble / `deck.gallery` / `pitch.com/gallery` / 站酷最新精选水准，执掌**视觉直觉、图文化融合、强字阶反差、反模板汤**及整套呼吸节奏 | **P0 否决红线（命中即推倒重排）**：<br>- 新建整套 PPT 跳过 Step 0 访谈或跳过跨平台看图门禁且未获豁免；<br>- **无关贴图壁纸与低表现力红线（v3.2.2 P0）**：拿与主题无关的石墙、楼梯、摆件当壁纸硬垫在表格/文字后面；或者整页明明在讲拆解、倍数落差、时间分配，却偷懒只排干文字而不画直观图表；<br>- **去 AI 味红线（v3.2 P0）**：每组文字外普遍套圆角玻璃框并贴左/顶缘 `2–3px` 彩色装饰条（`ACCENT_STRIPE_SPAM`）；四角堆砌无信息增量的全大写英文装饰眉题与自夸角标（`DEFENSIVE_MICRO_CHROME`）；全页字号缺乏尺度反差（辅字跟正文一样大）；<br>- **反卡片汤与反左右分栏单调红线**：连续 3 页以上卡片逻辑，或常规「左文右图」双栏占比超过 `35%` / 连续超过 2 页，或把同一张图重复裁切充当画廊。 |
| **② 演讲叙事与人话减字官** (`Narrative & Clarity Critic`) | 模拟坐在第 5 排的观众，检验 **3 秒看懂、极简人话、图表直觉与事实诚实度** | - **反文字臃肿与反防杠括弧病（v3.2.2 P0）**：**严禁倒逼作者往幻灯片正文里塞会计免责声明、长分母解释或防御性括弧说明！** 若页面正文臃肿（`Speak` 模式单页正文超过 ~65 字）、满屏括弧注释（如 `（余10%未明示）`、`（已扣维保，演示）`）或充满报告腔黑话，直接判 P0 砍字，把统计口径与细节全部赶进 **Speaker Notes**。<br>- **数学与比例硬查**：图表高度/宽度/面积必须与数字严格对应；有真实源文档时绝不捏造数字；标题必须是说人话的判断句。 |
| **③ 投影与交付质检员** (`Projection & PPTX Inspector`) | 放大检查物理硬伤、ECMA-376 OpenXML 防修复安全与 **有意图艺术重叠豁免** | - **有意图艺术重叠豁免（严禁误杀）**：明确放行 `G1` 人物/主体压巨字、`G3` 截图/卡片微倾错落叠压、`G5` 装饰图与样机破出画布边缘。<br>- **必须判 P0 的硬伤**：`audit_pptx_craft.py` 报出任何 `OOXML_REPAIR_RISK`、`DUPLICATE_SHAPE_ID`、`BROKEN_REL_TARGET`、`OFFICE_WRAP_RISK`；文字撞文字或越界裁切；背景对比度不足（小字用未压暗的亮黄/亮绿）；图片不等比拉伸、用 `cover` 意外裁切海报主体、或 AI 重画截图导致乱码；把正文文字烤死在图片里；残余 Emoji、伪双语眉毛词、纯黑 `#000000` 死底；字体过小后排看不清；**大标题/金句/短评末行出现 1–2 字中文单字孤行（Widow）**。 |

---

## 二、4–6 轮递进式验收流

```text
[完成 .pptx 构建]
        │
        ▼ 1. 运行 zero-dependency audit_pptx_craft.py 直检 OpenXML
        ▼ 2. 导出逐页高清预览 PNG（+ 一张全套缩略图 Contact Sheet 用于查节奏！）
┌─────────────────────────────────────────────────────────────────┐
│  3 位正交盲测审查员并行挑刺（只看 PNG / 缩略图 + 一句定位）     │
│  ① Deck Art Director   ② Narrative Architect   ③ PPTX Inspector │
└─────────────────────────────────────────────────────────────────┘
        │
        ▼ 定向修复 → 重新生成 .pptx → 重跑脚本与导图
  Round 1：创意总监 P0 反模板汤否决关 + 整套缩略图节奏检查（深浅交替/章节识别度）
  Round 2：演讲叙事与信息减法（删冗词、补判断句标题、降噪图表、补齐 Speaker Notes）
  Round 3：投影与交付硬指标（对比度、安全边距、字号下限、图片比例、零文字碰撞、去 Emoji）
  Round 4：顶级商业审美精修（微调基线对齐、行距、阴影透明度、图标一致性与 Morph 转场节拍）
  Round 5–6（如第 4 轮仍有 P1 或重点 P2，继续回归直到达标；**三轮熔断器**：若单页的溢出/撞字经过连续 3 轮微调仍未收敛，禁止第 4 轮硬抠像素，立刻回退重算骨架、精简文案或拆页）
```

**小技巧：生成一张全套缩略图拼图（Contact Sheet）**
用 PIL 把所有幻灯片 PNG 缩成 `4 列` 或 `5 列` 网格拼成一张图，专门喂给 ① 创意与版式总监。很多单页看着还行、连翻起来却单调死板或重复撞型的问题，在缩略图网格里 1 秒就会暴露。

---

## 三、问题定级与退出门禁

- **`P0`（必须返工）**：模板汤连击、跳过看图门禁、正文烤成死图、文字碰撞或溢出裁切、图片拉伸、低对比度、`Speak` 字号过小、纯黑 `#000` 死底、残余 Emoji/伪双语、全套毫无节奏起伏。
- **`P1`（高价值精修）**：图表未高亮重点数据、标题停留在名词标签、相邻页布局太像、阴影太脏太重、Speaker Notes 缺失、图标粗细混用。
- **`P2`（精致微调）**：局部行距与字距微调、数字对齐、留白比例细修。

**硬收敛退出条件**：
- 至少完成 **`4` 轮**完整检测与审查；
- `audit_pptx_craft.py` 达成 **`0 Error`**（含 `OOXML_REPAIR_RISK`、`OFFICE_WRAP_RISK`、`DUPLICATE_SHAPE_ID`、`BROKEN_REL_TARGET` 全部清零，并核查 `CJK_NO_EA` 警告）；
- **`0` 个 `P0` + `0` 个 `P1` + 三位审查员综合均分 `>= 9.0 / 10`**。
- 若本机无 PPTX→PNG 渲染器，诚实注明「已完成 OpenXML 自动检查，视觉盲测需用户提供导出截图或安装 LibreOffice」，绝不虚报视觉通过。

---

## 四、审查 Subagent 标准 Prompt 模板

```text
Inspect the rendered slide PNG(s) at: <SLIDE_PNG_OR_CONTACT_SHEET_PATH>
Target context (short): "<场景受众，克制度 L1/L2/L3，模式 Speak/Read>"

You are an INDEPENDENT BLIND REVIEWER acting strictly as: <Deck Art Director / Narrative & Info Architect / Projection & PPTX Inspector>.
Do NOT praise politely. Benchmark ruthlessly against top presentations on deck.gallery, pitch.com/gallery, Behance, and ZCOOL.
Note: intentional Type-Behind-Subject, tilted screenshot stacks, and off-canvas image/prop bleed are ALLOWED; flag only accidental text-on-text collisions, unreadable contrast, clipped text, stretched images, or template soup.

Return:
1. Overall Score (1-10) + Verdict (PASS / REVISE).
2. Issues tagged P0 / P1 / P2 with: Slide #, exact area, concrete symptom, and actionable fix.
```
