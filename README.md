# human-craft-ppt

面向多款 AI Agent 客户端的演示文稿艺术指导与可编辑 `.pptx` 工程规范 Skill（v3.1.0），适用于发布会 Keynote、年度述职、高管汇报、融资路演、商业提案、案例复盘与交互式网页演示。

它把常规 AI 做 PPT 的默认套路反过来：先通过访谈锁清受众、判断与真实数据口径，再按 33 种内容逻辑决定构图和图表形态，硬控圆角白卡与左右分栏比例，把生图净空、3D 质感与排版绑在一起规划，最后通过 HTML→PPTX 编译与 ECMA-376 OpenXML 体检脚本交付打开不报错、文字与表格全部可编辑的 `.pptx` 文件。

## 效果对比展示（同题同数据：默认 AI vs human-craft-ppt v3.1）

> 下方展示的所有企业数字、产品型号与商业指标均为效果演示用的虚构案例。

### 20 个跨行业主题全景总览

![20 组跨行业主题 Before/After 对比总览](./docs/showcase/overview_20_cases.jpg)

### 精选 8 组高清细节对比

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

## 核心能力与设计思想

- **先定方向与品位协议（Step 0–2）**
  新建整套 PPT 前先做 5–10 问方向访谈，产出 `deck-brief.md`（锁定受众、招牌动作、语义色彩账本与真实数据边界）；正文按 33 种内容概念逻辑路由版式与图表，拒绝凭空套模板。
- **反卡片汤 + 反左右分栏单调（v3.1 硬指标）**
  全套禁止连续超过 2 页卡片网格，同时将常规「左文右图」两栏比例压在 `<= 35%`（禁止连续超过 2 页），内置 `N1–N8` 八种经过实测验证的非左右空间骨架（上下双幕、全景画框压边、全宽报头三联、斜切剖面配底标尺、居中银幕大片、上硬件舞台下四列阶梯、角落铭牌配底横幅、全幅 3D 沙盘配底栏）。
- **10 大视觉流派 + 26 种无图原生视觉语言**
  有图环境支持 `V1–V8` 电影感大片、3D 硬件/地形雕塑、真透明抠图压巨字、预渲染毛玻璃与 CleanShot X 程序化截图装裱（严禁同图多裁充画廊）；无生图工具或纯理性场景自动切入 `V9` 编辑杂志、`V10` 瑞士锁定或 26 种纯矢量绘制语言（水墨、技术蓝图、等高线、电路板、热敏小票、报纸头版等）。
- **18 种多样化图表与受约束品牌配色**
  内置零依赖 `scripts/gz-theme.mjs`（OKLCH + WCAG + APCA 校验），给出企业主色即可派生安全可读的语义色板；图表覆盖瀑布、桑基、华夫格、哑铃、坡度、双层雷达、四象限等 18 种形态，严守零基线等比。
- **防修复 OpenXML 编译与自动体检**
  内置 `scripts/html_to_pptx.py` 将精装 `1280×720` HTML 编译为可编辑 `.pptx`（文字、表格、备注均为原生对象，背景复杂光影与毛玻璃保留高清视觉），并配零依赖 `scripts/audit_pptx_craft.py` 自动扫描 ECMA-376 子节点顺序、重复 Shape ID、Office 折行风险与中文字体 `<a:ea>` 缺失。

---

## 多 Agent 适配与安装

本仓库遵循开放的 `SKILL.md` 规范，已内置跨客户端适配说明（`references/agent-adapters.md`）、Cursor 规则适配器（`adapters/cursor/human-craft-ppt.mdc`）与一键多端安装脚本（`scripts/install.sh`）。

### 方式一：使用 Agent Skills CLI 一键安装（推荐）

```bash
npx skills add a1271981054/human-craft-ppt
```

### 方式二：克隆后自动同步到本机全部已安装的 Agent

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
| **Codex CLI** | `~/.codex/skills/human-craft-ppt` | `.codex/skills/human-craft-ppt` | 支持 `$human-craft-ppt` 或自然语言触发 |
| **WorkBuddy / CodeBuddy** | `~/.codebuddy/skills/human-craft-ppt`<br>`~/.workbuddy/skills/human-craft-ppt` | `.codebuddy/skills/human-craft-ppt` | 安装脚本会自动同步两个目录 |
| **ZCode** | `~/.zcode/skills/human-craft-ppt` | `.zcode/skills/human-craft-ppt` | 自动发现 `SKILL.md` |
| **Qoder / Qoder CN** | `~/.qoder/skills/human-craft-ppt`<br>`~/.qoder-cn/skills/human-craft-ppt` | `.qoder/skills/human-craft-ppt` | 国际版与国内版均支持 |
| **DSH (DeepSeek Harness)** | `~/.dsh/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | 同时兼容读取 `~/.agents/skills` 与 `~/.codex/skills` |
| **Cursor** | `~/.cursor/skills/human-craft-ppt` | `.cursor/skills/human-craft-ppt`<br>`.cursor/rules/human-craft-ppt.mdc` | 同时提供原生 Skill 与 `.mdc` 规则适配器 |
| **Claude Code** | `~/.claude/skills/human-craft-ppt` | `.claude/skills/human-craft-ppt` | 支持 `/human-craft-ppt` 调用 |
| **Antigravity / Gemini** | `~/.gemini/config/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | 支持 `/human-craft-ppt` 与多子代理协同 |
| **Trae / OpenCode** | `~/.trae/skills/human-craft-ppt`<br>`~/.opencode/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | 按需用 `--agent trae,opencode` 启用 |

---

## 使用方式

在任意已安装的 Agent 中直接调用技能并描述你的汇报主题：

```text
/human-craft-ppt 帮我做一份 12 页的年度述职报告 PPT，先按 Step 0 问我关键信息再定版式和风格。
```

```text
用 human-craft-ppt 把现有的 pitch-deck.pptx 做一次视觉与 OpenXML 全面体检，先跑 audit_pptx_craft.py 再按 N1–N8 重构单调页面。
```

### 独立运行内置脚本

```bash
# 1. 根据企业主色生成通过 WCAG + APCA 校验的主题色板（零依赖 Node.js）
node scripts/gz-theme.mjs brand "#4D6BFE" --family magazine
node scripts/gz-theme.mjs brand "#FF6B35" --family swiss

# 2. 将 1280×720 精装 HTML 编译为可编辑 .pptx 并导出逐页预览图
uv run --with python-pptx --with pillow --with playwright \
  python3 scripts/html_to_pptx.py deck.html output.pptx --preview-dir ./preview

# 3. 零依赖 OpenXML 防修复与工艺直检（ECMA-376 / 折行 / 字体 / 碰撞）
python3 scripts/audit_pptx_craft.py output.pptx --mode speak --level L2
```

---

## 目录结构

```text
human-craft-ppt/
├── SKILL.md                                     # 技能总入口：v3.1 铁律、7 步流程与多端映射
├── README.md                                    # 说明文档与 20 组前后对比画廊
├── LICENSE                                      # MIT 开源协议
├── adapters/
│   └── cursor/
│       └── human-craft-ppt.mdc                  # Cursor Rules 适配器
├── docs/
│   └── showcase/                                # README 展示用的前后对比高清图集
├── scripts/
│   ├── install.sh                               # 多 Agent 一键安装与同步脚本
│   ├── html_to_pptx.py                          # HTML→可编辑 .pptx 编译器 + 预览导出
│   ├── audit_pptx_craft.py                      # 零依赖 ECMA-376 OpenXML 与工艺审查脚本
│   └── gz-theme.mjs                             # 零依赖 OKLCH + WCAG + APCA 品牌主题生成器
└── references/
    ├── agent-adapters.md                        # Codex / WorkBuddy / ZCode / Qoder / DSH / Cursor 适配与降级手册
    ├── discovery-interview.md                   # Step 0 方向访谈与创作简报模板
    ├── ppt-visual-research.md                   # 跨平台现代 PPT 真实看图调研流程
    ├── design-intelligence-and-form.md          # 品位协议、33 概念决策表、反卡片与反均匀审计
    ├── slide-spatial-composition.md             # 呼吸节奏、G1–G6 构图语法与 N1–N8 非左右空间骨架
    ├── visual-style-engines-ppt.md              # 10 大视觉流派、多通道生图与 F1–F9 融合技法
    ├── editorial-swiss-and-visual-languages.md  # V9 杂志、V10 瑞士锁定、26 种无图语言与交互 HTML 规范
    ├── data-visualization-gallery.md            # 18 种多样化数据与信息图表图谱
    ├── pptx-tokens-surfaces-icons.md            # 对比度、双模式字阶、字体链与三线表规范
    ├── editable-pptx-engineering.md             # HTML→PPTX 与 ECMA-376 防修复工程细则
    └── multi-agent-ppt-review.md                # 3 角色正交盲测协议与 P0 否决红线
```

## 参考与致谢

本技能在 `human-craft-ui` 构图体系基础上，融合吸收了开源社区多个高分演示项目的设计与工程经验，包括 `op7418/guizang-ppt-skill`、`addsumtech/slides_maker` 等，并结合 20 组跨行业 A/B 实测案例迭代至 v3.1。
