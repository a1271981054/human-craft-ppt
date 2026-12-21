# 多 Agent 客户端适配与降级指南（Multi-Agent Adapters）

`human-craft-ppt` 遵循开放的 **Agent Skills (`SKILL.md`)** 规范，一套源码即可在主流 AI 编程与办公 Agent 客户端直接运行。

---

## 一、支持客户端与默认技能目录对照

| Agent 客户端 | 用户级全局目录 | 项目级目录 | 触发方式 |
|---|---|---|---|
| **通用共享目录（推荐底座）** | `~/.agents/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | 供多客户端软链共享 |
| **Codex CLI** | `~/.codex/skills/human-craft-ppt` | `.codex/skills/human-craft-ppt` | `$human-craft-ppt` 或自然语言提及 |
| **WorkBuddy / CodeBuddy** | `~/.codebuddy/skills/human-craft-ppt`<br>（及 `~/.workbuddy/skills/human-craft-ppt`） | `.codebuddy/skills/human-craft-ppt` | `/human-craft-ppt` 或自然语言触发 |
| **ZCode** | `~/.zcode/skills/human-craft-ppt` | `.zcode/skills/human-craft-ppt` | `/human-craft-ppt` 或自然语言触发 |
| **Qoder / Qoder CN** | `~/.qoder/skills/human-craft-ppt`<br>（国内版 `~/.qoder-cn/skills/human-craft-ppt`） | `.qoder/skills/human-craft-ppt` | `/` 呼出技能列表或对话触发 |
| **DSH (DeepSeek Harness)** | `~/.dsh/skills/human-craft-ppt`<br>（同时兼容读取 `~/.agents/skills/` 与 `~/.codex/skills/`） | `.agents/skills/human-craft-ppt` | 对话中指定 `human-craft-ppt` |
| **Cursor** | `~/.cursor/skills/human-craft-ppt` | `.cursor/skills/human-craft-ppt`<br>（附 `.cursor/rules/human-craft-ppt.mdc`） | `/human-craft-ppt` 或规则自动匹配 |
| **Claude Code** | `~/.claude/skills/human-craft-ppt` | `.claude/skills/human-craft-ppt` | `/human-craft-ppt` |
| **Antigravity / Gemini** | `~/.gemini/config/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | `/human-craft-ppt` |
| **Trae / Trae CN** | `~/.trae/skills/human-craft-ppt`<br>（国内版 `~/.trae-cn/skills/human-craft-ppt`） | `.trae/skills/human-craft-ppt` | 技能面板或对话触发 |
| **OpenCode** | `~/.opencode/skills/human-craft-ppt` | `.agents/skills/human-craft-ppt` | 对话指定或技能目录自动发现 |

一键同步到本机已安装的全部客户端：

```bash
bash scripts/install.sh --detected
```

---

## 二、不同客户端的工具能力自动降级矩阵

不同 Agent 暴露的内置工具名称各异，执行 Step 0–Step 6 时按实际环境自动映射，**不得因为缺少某个特定工具名而卡死**：

| 流程环节 | 完整能力环境（如 Antigravity / Claude Code） | 通用精简环境（如 Codex / DSH / WorkBuddy / ZCode / Qoder / Cursor） |
|---|---|---|
| **Step 0：5–10 问方向访谈** | 调用交互式多选控件（如 `ask_question`）分 2 轮确认 | 直接输出精简编号问题列表（标注默认推荐项），等用户回复序号后再落 `deck-brief.md` |
| **Step 1：现代 PPT 视觉调研** | 用内置浏览器子代理访问 Behance / Dribbble / Deck.Gallery / 站酷截屏看图 | 有浏览器 MCP / Playwright 时直接截屏；无浏览器工具时改用 Web Search 检索结构参考，并诚实注明未做实机看图 |
| **Step 3：定制生图与看图质检** | 调用 `imagegen` MCP / 内置生图子代理 + 多模态读图工具验图 | 若配置了任意生图 MCP 或 OpenAI / 即梦 API 则直接调用；**若无任何生图工具，自动切换至 `V9` 编辑杂志、`V10` 瑞士锁定或 26 种无图原生视觉语言**，或请用户提供本地素材 |
| **Step 5：HTML → `.pptx` 编译** | `uv run --with python-pptx --with pillow --with playwright python3 scripts/html_to_pptx.py ...` | 支持 `uv run` 或标准 `python3`（需 `python-pptx`、`pillow`、`playwright`）；无 Chromium 浏览器时可直接使用 `python-pptx` 原生路径（路径 B）或交付单文件交互式 HTML 演示（路径 C） |
| **Step 6：多角色盲测验收** | 派发 3 个独立隔离的审查子代理并行审视 `preview/contact_sheet.png` | 支持子代理的客户端正常派发；单线程 Agent 按 `multi-agent-ppt-review.md` 的 3 角色清单做三轮分视角自检 + **必跑零依赖 `scripts/audit_pptx_craft.py`** |

---

## 三、跨操作系统脚本运行说明

- **脚本零路径硬编码**：所有脚本（`scripts/gz-theme.mjs`、`scripts/html_to_pptx.py`、`scripts/audit_pptx_craft.py`）均只依赖自身相对路径，在任意客户端目录中执行效果一致。
- **macOS Apple Silicon 提示**：若本机同时装有 Rosetta x86 Python 与 Homebrew ARM64 Python，运行 Playwright 建议显式使用 ARM64 Python（如 `uv run --python /opt/homebrew/bin/python3 ...`）以避免架构不匹配或 TCC 权限阻塞。
- **Windows / Linux**：直接运行 `python3 scripts/audit_pptx_craft.py output.pptx` 与 `node scripts/gz-theme.mjs brand "#4D6BFE" --family swiss` 即可，均无第三方依赖。
