# human-craft-ppt

面向多款 AI Agent 客户端的演示文稿艺术指导与可编辑 `.pptx` / `.pdf` 工程规范 Skill（**v3.3.0**），覆盖日常职场汇报（季度复盘、跨部门排期、学术答辩、B2B 提案、管理洞察）与发布会级 Keynote（融资路演、产品发布、年度述职）。

v3.3 在 v3.2 基础上进一步吸收 **Pentagram 米兰三年展、Behance 2026 年度数据报告（The DataFace）、苏黎世瑞士海报与徕卡工业仪器美学**，彻底告别 Excel / ProcessOn 扁平办公软件味，落定五项核心能力：
- **获奖级平面构成 + 像素等比图表（v3.3 新增）**：升级 [workplace-light-patterns.md](./references/workplace-light-patterns.md)，把黑白纪实摄影叠朱红端线阶梯、满高群青闸门海报、暖石顶刊跨页、徕卡同直径虚线参照圈、构成主义 96 格比例马赛克直接固化进日常职场模板 `W1–W6`。
- **去「高级 AI 味」硬红线（P0）**：禁彩色装饰竖条/横条、禁每组文字套半透明玻璃框、禁四角堆砌无信息增量的全大写英文角标，单页严守单一主强调色，并内置自动化扫描规则（`ACCENT_STRIPE_SPAM` / `DEFENSIVE_MICRO_CHROME` / `MULTI_ACCENT_CLUTTER`）。
- **极简人话与防杠括号清零**：正文严守 40–65 字人话表达，所有统计口径、分母与测试备注自动收纳至演讲者备注（Speaker Notes）。
- **即拷即用提示词 + 常见问题 + DSH 一键安装（P2）**：给出 4 套直接可复制的开场指令与费用、生图、无图降级说明。
- **16:9 演示 PDF 与 A4 阅读 PDF 双导出（P3）**：内置 `scripts/html_to_pdf.py`，一份 HTML 源码同步输出可编辑 `.pptx` 与矢量文字可选中的打印级 `.pdf`。

---

## v3.3 日常职场与学术获奖平面实测（5 组新对比）

> **核心理念：字极少、说人话、把数据做成平面海报构成、让摄影和图表融为一体。** 彻底拒绝圆角彩条 AI 模板、无关洞石壁纸，也拒绝扁平办公软件图表味。下方 5 组案例均通过 `audit_pptx_craft.py` 自动化体检（**`0 ERROR`**）及 3 角色独立盲测复核，所有统计与测算口径完整保存在演讲者备注（Speaker Notes）中。

![v3.3 5 组日常职场与学术 Before/After 对比总览](./docs/showcase/v32_workplace_5cases.jpg)

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/showcase/v32_01_q3_review.jpg" alt="01 季度经营复盘：黑白纪实仓储摄影配朱红端线等比阶梯条" width="100%" />
      <br /><sub><b>v3.3 · 01 经营复盘</b>（The DataFace 纪实阶梯：黑白仓库底图 + 严格 52:24:14 朱红端线等比条）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/showcase/v32_02_gantt_schedule.jpg" alt="02 双十一项目排期：苏黎世瑞士海报与满高群青蓝封版闸门柱" width="100%" />
      <br /><sub><b>v3.3 · 02 项目排期</b>（苏黎世瑞士海报：深黑脊柱 × 暖骨网格 × 满高群青蓝封版闸门柱）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/showcase/v32_03_academic_defense.jpg" alt="03 学术答辩实验页：暖石跨页、直角黑白芯片微距与帕累托主图" width="100%" />
      <br /><sub><b>v3.3 · 03 学术答辩</b>（顶刊跨页：暖石左栏与黑白芯片微距 + 精准帕累托白底墨边散点与三线表）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/showcase/v32_04_b2b_proposal.jpg" alt="04 光学产线改造方案：极星洁净室实景、徕卡准星、35倍标尺条与1/63等比圆" width="100%" />
      <br /><sub><b>v3.3 · 04 方案对照</b>（徕卡仪器风：洁净室镜片准星 + 35× 标尺条 + 同直径虚线参照圈 1/63 面积圆）</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="./docs/showcase/v32_05_editorial_essay.jpg" alt="05 团队效率洞察：Pentagram 米兰三年展构成主义 96 格议题马赛克海报" width="52%" />
      <br /><sub><b>v3.3 · 05 效率洞察</b>（Pentagram 三年展马赛克：96 格构成主义朱红/墨黑体块 + 132px 衬线巨数）</sub>
    </td>
  </tr>
</table>

---

## v3.1 发布会与跨行业视觉实测（20 组全景 + 精选 8 组）

> 以下为大视觉发布会、品牌大片与 3D 雕塑路线实测，数据同为虚构演示案例。

![20 组跨行业主题 Before/After 对比总览](./docs/showcase/overview_20_cases.jpg)

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/showcase/01_data_dark.jpg" alt="01 核心数据大字报：暗黑混凝土展厅电车大片 + 华夫格" width="100%" />
      <br /><sub><b>01 · 核心数据页</b>（暗黑电车影棚大片 + 144px 巨数 + 华夫格）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/showcase/02_pocket_camera.jpg" alt="02 旗舰产品页：磁吸口袋相机破屏微距" width="100%" />
      <br /><sub><b>02 · 旗舰产品页</b>（82g 磁吸口袋相机破屏微距 + 零卡片参数）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/showcase/03_editorial_toc.jpg" alt="03 年报目录页：杂志画报与发丝线目录" width="100%" />
      <br /><sub><b>03 · 杂志风目录页</b>（全出血空间实拍 + 极简发丝线议程）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/showcase/04_obsidian_peak.jpg" alt="04 竞争沙盘页：3D 黑曜石等高线山峰雕塑" width="100%" />
      <br /><sub><b>04 · 竞争格局页</b>（全幅 3D 黑曜石等高线山峰 + 底部三栏情报底座）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/showcase/12_coffee_noir.jpg" alt="12 光影画册页：上下双幕暗调铜器手冲" width="100%" />
      <br /><sub><b>12 · 光影画册页</b>（N1 上下双幕构图 + 底部三栏烫金风味账本）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/showcase/13_kyoto_washi.jpg" alt="13 手账拼贴页：全景画框与底部微倾纸签" width="100%" />
      <br /><sub><b>13 · 手账拼贴页</b>（N2 全景画框 + 底部三联微倾和纸便签）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./docs/showcase/19_gpu_matrix.jpg" alt="19 算力选型页：上硬件舞台与下四列阶梯底座" width="100%" />
      <br /><sub><b>19 · 方案选型页</b>（N6 上 GPU 芯片舞台 + 下四列阶梯抬升刀片）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./docs/showcase/20_atelier_runway.jpg" alt="20 高定复盘页：角落铭牌与底部杂志横幅" width="100%" />
      <br /><sub><b>20 · 品牌复盘页</b>（N7 左上悬浮铭牌 + 满屏秀场 + 底部大字报横幅）</sub>
    </td>
  </tr>
</table>

---

## 直接复制就能用的 4 条开场提示词

装好技能后，把下面任意一条发给你的 Agent，把括号里的内容换成你的真实材料即可：

**1. 日常职场浅色汇报（零配图也能直接出片）**
```text
/human-craft-ppt 帮我把这份【季度复盘 / 项目排期 / 年度述职】材料做成 10 页日常浅色 PPT，走 W1–W6 无框纯净纸面风格，禁止玻璃卡片和装饰彩条，先按 Step 0 问我关键信息再定版式。
```

**2. 学术答辩与论文实验汇报**
```text
/human-craft-ppt 帮我把这篇论文的核心方法与实验数据做成 12 页学术答辩 PPT，走顶刊三线表与清晰矢量图表路线，单页只留一个主强调色，最后导出可编辑 .pptx 和 16:9 PDF。
```

**3. 产品发布会 / 商业路演（大图视觉路线）**
```text
/human-craft-ppt 帮我做一份 15 页【产品发布会 / A 轮融资路演】PPT，按 Step 0 访谈定好视觉流派和招牌动作，常规左右分栏压在 35% 以内，穿插 N1–N8 构图并导出可编辑 .pptx。
```

**4. 旧稿改版与 OpenXML 体检**
```text
用 human-craft-ppt 给这份【pitch-deck.pptx】做全面视觉和工程体检：先跑 audit_pptx_craft.py 查修复风险、折行和 AI 模板味，再重构单调页面并重新导出 .pptx 与 PDF。
```

---

## 多 Agent 适配与安装

本仓库遵循开放的 `SKILL.md` 规范，已内置跨客户端适配说明（`references/agent-adapters.md`）、Cursor 规则适配器（`adapters/cursor/human-craft-ppt.mdc`）与一键多端安装脚本（`scripts/install.sh`）。

### 方式一：Agent Skills CLI 一键安装（推荐）

```bash
npx skills add a1271981054/human-craft-ppt
```

### 方式二：DSH（DeepSeek Harness）一键安装

```bash
mkdir -p ~/.agents/skills && git clone https://github.com/a1271981054/human-craft-ppt.git ~/.agents/skills/human-craft-ppt && bash ~/.agents/skills/human-craft-ppt/scripts/install.sh --agent dsh
```

### 方式三：自动同步到本机全部已安装的 Agent

支持自动检测并软链至 **Codex、WorkBuddy / CodeBuddy、ZCode、Qoder / Qoder CN、DSH (DeepSeek Harness)、Cursor、Claude Code、Antigravity / Gemini、OpenCode、Trae / Trae CN**：

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/a1271981054/human-craft-ppt.git ~/.agents/skills/human-craft-ppt
bash ~/.agents/skills/human-craft-ppt/scripts/install.sh --detected
```

也可以指定单个或多个客户端安装，或安装到具体项目目录：

```bash
# 指定客户端安装（逗号分隔）
bash ~/.agents/skills/human-craft-ppt/scripts/install.sh --agent codex,workbuddy,zcode,qoder,dsh,cursor

# 安装到所有支持的全局目录
bash ~/.agents/skills/human-craft-ppt/scripts/install.sh --all

# 安装到单个项目目录（同时写入 .agents/skills、.cursor/skills 与 .cursor/rules/human-craft-ppt.mdc）
bash ~/.agents/skills/human-craft-ppt/scripts/install.sh --project /path/to/your-project

# 查看当前各 Agent 挂载状态
bash ~/.agents/skills/human-craft-ppt/scripts/install.sh --status
```

### 各 Agent 客户端默认加载路径对照

| Agent 客户端 | 全局技能路径 | 项目级路径 | 说明 |
|---|---|---|---|
| **通用共享目录** | `~/.agents/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | 推荐作为唯一源码目录，其他客户端软链指向此处 |
| **DSH (DeepSeek Harness)** | `~/.dsh/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | 同时兼容读取 `~/.agents/skills` 与 `~/.codex/skills` |
| **Codex CLI** | `~/.codex/skills/human-craft-ppt` | `.codex/skills/human-craft-ppt` | 支持 `$human-craft-ppt` 或自然语言触发 |
| **WorkBuddy / CodeBuddy** | `~/.codebuddy/skills/human-craft-ppt`<br>`~/.workbuddy/skills/human-craft-ppt` | `.codebuddy/skills/human-craft-ppt` | 安装脚本会自动同步两个目录 |
| **ZCode** | `~/.zcode/skills/human-craft-ppt` | `.zcode/skills/human-craft-ppt` | 自动发现 `SKILL.md` |
| **Qoder / Qoder CN** | `~/.qoder/skills/human-craft-ppt`<br>`~/.qoder-cn/skills/human-craft-ppt` | `.qoder/skills/human-craft-ppt` | 国际版与国内版均支持 |
| **Cursor** | `~/.cursor/skills/human-craft-ppt` | `.cursor/skills/human-craft-ppt`<br>`.cursor/rules/human-craft-ppt.mdc` | 同时提供原生 Skill 与 `.mdc` 规则适配器 |
| **Claude Code** | `~/.claude/skills/human-craft-ppt` | `.claude/skills/human-craft-ppt` | 支持 `/human-craft-ppt` 调用 |
| **Antigravity / Gemini** | `~/.gemini/config/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | 支持 `/human-craft-ppt` 与多子代理协同 |
| **Trae / OpenCode** | `~/.trae/skills/human-craft-ppt`<br>`~/.opencode/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | 按需用 `--agent trae,opencode` 启用 |

---

## 常见问题（FAQ）

- **这个 Skill 免费吗？**
  完全免费，采用 MIT 协议开源，无任何技能订阅费；运行时只消耗你自己在 Cursor / Codex / DSH / Claude Code 等客户端里的模型额度。
- **配图是自动生成的吗？没有接生图工具能用吗？**
  如果你的客户端配了生图工具（如内置生图子代理、即梦 / NanoBanana / OpenAI Image MCP），遇到发布会或方案大片页时会自动按留白净空要求生图。如果没有配生图工具，或者你做的是季度复盘、甘特排期、学术答辩这类日常汇报，直接走 v3.2 的浅色无图路线（`W1–W6`、`V9` 杂志风、`V10` 瑞士风及 26 种矢量绘制语言），零配图一样能直接交付。
- **导出的 PPT 文字能改吗？能不能顺便导 PDF？**
  能。`scripts/html_to_pptx.py` 会把所有标题、正文、表格和演讲备注编译为原生可编辑的 PowerPoint 对象，且通过 ECMA-376 防修复体检；需要传阅或打印时，直接用 `scripts/html_to_pdf.py` 导出 16:9 演示 PDF 或 A4 阅读 PDF，PDF 里的文字全部保持矢量可选中。

---

## 独立运行内置脚本

```bash
# 1. 根据企业主色生成通过 WCAG + APCA 校验的主题色板（零依赖 Node.js）
node scripts/gz-theme.mjs brand "#1A429F" --family magazine
node scripts/gz-theme.mjs brand "#C83E2B" --family swiss

# 2. 将 1280×720 精装 HTML 编译为可编辑 .pptx 并导出逐页预览图与缩略图拼图
uv run --with python-pptx --with pillow --with playwright \
  python3 scripts/html_to_pptx.py deck.html output.pptx --preview-dir ./preview

# 3. 同源 HTML 一键导出打印级 16:9 演示 PDF 或 A4 排版 PDF（矢量文字可选中）
uv run --with playwright python3 scripts/html_to_pdf.py deck.html output_slides.pdf --mode slide
uv run --with playwright python3 scripts/html_to_pdf.py report.html output_a4.pdf --mode a4

# 4. 零依赖 OpenXML 防修复与 v3.2 防 AI 味直检
python3 scripts/audit_pptx_craft.py output.pptx --mode speak --level L2
```

---

## 目录结构

```text
human-craft-ppt/
├── SKILL.md                                     # 技能总入口：v3.2 六条铁律、7 步流程与多端映射
├── README.md                                    # 说明文档、即用提示词、FAQ 与 25 组前后对比画廊
├── LICENSE                                      # MIT 开源协议
├── adapters/
│   └── cursor/
│       └── human-craft-ppt.mdc                  # Cursor Rules 适配器
├── docs/
│   └── showcase/                                # README 展示用的前后对比高清图集（含 v3.2 5 组新案例）
├── scripts/
│   ├── install.sh                               # 多 Agent 一键安装与同步脚本（含 DSH / Codex / Cursor 等）
│   ├── html_to_pptx.py                          # HTML→可编辑 .pptx 编译器 + 逐页预览与 Contact Sheet 导出
│   ├── html_to_pdf.py                           # v3.2 新增：HTML→16:9 演示 PDF / A4 阅读 PDF 导出器
│   ├── audit_pptx_craft.py                      # 零依赖 OpenXML 与 v3.2 防 AI 味审查脚本
│   └── gz-theme.mjs                             # 零依赖 OKLCH + WCAG + APCA 品牌主题生成器
└── references/
    ├── workplace-light-patterns.md              # v3.2 新增：日常职场浅色系 W1–W6 骨架与去 AI 味红线
    ├── agent-adapters.md                        # Codex / WorkBuddy / ZCode / Qoder / DSH / Cursor 适配手册
    ├── discovery-interview.md                   # Step 0 方向访谈与创作简报模板
    ├── ppt-visual-research.md                   # 跨平台现代 PPT 真实看图调研流程
    ├── design-intelligence-and-form.md          # 品位协议、33 概念决策表、反卡片与反均匀审计
    ├── slide-spatial-composition.md             # 16:9 构图语法 G1–G6、10 大页型拓扑与 N1–N8 非左右骨架
    ├── visual-style-engines-ppt.md              # 10 大视觉流派、多通道生图与 F1–F9 融合技法
    ├── editorial-swiss-and-visual-languages.md  # V9 杂志、V10 瑞士锁定、26 种无图语言与交互 HTML 规范
    ├── data-visualization-gallery.md            # 18 种多样化数据与信息图表图谱
    ├── pptx-tokens-surfaces-icons.md            # 对比度、双模式字阶、字体链与三线表规范
    ├── editable-pptx-engineering.md             # HTML→PPTX 与 ECMA-376 防修复工程细则
    └── multi-agent-ppt-review.md                # 3 角色正交盲测协议与 v3.2 P0 否决红线
```

## 参考与致谢

本技能在 `human-craft-ui` 构图体系基础上，融合吸收了开源社区多个高分演示项目的设计与工程经验（包括 `op7418/guizang-ppt-skill`、`addsumtech/slides_maker` 等），并结合 25 组跨行业与日常职场 A/B 实测案例及多轮盲测迭代至 v3.2。
