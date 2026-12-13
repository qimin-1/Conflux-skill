# conflux-skill

[Contributing](CONTRIBUTING.md) · [Architecture](ARCHITECTURE.md) · [Security](SECURITY.md)

> A complete, battle-tested "user working rules" skill for AI coding assistants: **22 core rules (`C1–C22`) + 15 scenario chapters (`05–19`) + deterministic hard-hook scripts + reusable templates**, designed for both **1M-context batch preloading** and **on-demand loading**. Makes the AI verify before concluding, self-test before delivering, investigate before dangerous operations, build to a project-scaled engineering & **multi-contributor collaboration standard** (eliminating the "solo AI codebase must be rewritten when collaborating on GitHub" trap) — and, through a **frozen user framework** (v3 prediction system), grow from "say one, do one" into "say once, do a chain."

一套给 AI 编程助手用的完整「用户工作规则」技能体系：**22 条核心规则（C1–C22）+ 15 个场景章节（05–19）+ 可执行确定性硬钩子脚本 + 标准工程模板**，同时兼容 **百万上下文批量预载** 与 **按需加载**。目标：让 AI 少猜、少漏、少越权、写出的项目天然支持多人开源协作、并且越用越懂你。

## 核心亮点

- **C1–C22 核心规则**：先答后做与门禁消歧（C1/C2）、先查证再结论（C5）、改后必自测（C6）、危险操作先侦查（C9）、配置读写路径审计与不重启热验证（C17）、系统内部搜索三铁律（C18）、兜底透明 + 自决清单（C19）、按项目分级的工程规范（C20）、**多人与开源协作就绪设计（C21，告别“只适合单人+AI 开发、别人想一起协作就得推倒重写”）**、**产物归位（C22：过程中产生的所有文件只放在同一个项目/任务文件夹里，不再散落桌面和各处）**。
- **15 个广谱中性场景章节（`05–19`）**：覆盖 Bug 根因科学诊断、全链路改后自测（含超时/幂等/并发取消/UTF-8/UTC/精确金额）、真浏览器前端验证与 UI 设计底线、五维全面体检、服务器运维与在线数据库迁移演进、公开暴露面全历史脱敏门禁、技术选型与防幻觉包供应链核验、深度思考预算、子代理分级保护、规则金库同步、记忆系统探测、意图预测与冷启动引导、工程规范、**多人开源协作架构与无密钥本地启动（第 18 章）**、**AI/LLM/Agent 应用安全与熔断工程（第 19 章）**。
- **软硬双层钩子架构（`SKILL.md` §6 + `scripts/` + `hooks/`）**：除了 13 项原子化输出前自检清单 + 标准回复输出骨架（§7），自带零依赖 Python 硬钩子脚本（`Stop` 回复门禁校验、`PreToolUse` 高危命令拦截与乱放文件拦截、Git `pre-push` 全历史脱敏扫描、SHA-256 规则金库同步与跨引用自检）。
- **v3 意图预测体系（含 Git 防误提与新用户冷启动）**：冻结用户框架 + 限额备注层修正；支持优先读写本地忽略的 `*.local.md` 私密副本，物理杜绝个人画像误提交；新增 `v0 -> v1` 空模板首次建档引导协议。

完整说明与平台配置见 [`conflux-skill/README.md`](conflux-skill/README.md)，共建规范见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

## 目录结构

```text
conflux-skill/
  SKILL.md                    主入口：执行时机表(含百万上下文预载档位) + C1–C22 + 13项输出门禁 + 标准输出骨架
  user-framework.md           冻结用户框架【5列空白模板】（私密使用建议复制为 user-framework.local.md）
  framework-annotations.md    框架备注层【空白模板】（私密使用建议复制为 framework-annotations.local.md）
  references/                 15 个场景章节（05–19）
  scripts/                    零依赖确定性门禁与工具脚本（输出校验/高危拦截/文件归位检查/脱敏扫描/金库同步/自检/安装）
  hooks/                      Claude Code / Cursor / Git pre-push 硬钩子即插即用配置
  templates/                  项目标准模板（ARCHITECTURE / CONTRIBUTING / DEPLOY_STATUS / CHANGELOG_DEV 等）
  evals/                      11 大核心场景回归评测集（scenarios.md）
  LICENSE                     MIT
```

## 一键安装（支持主流 AI 编程工具）

运行内置安装器（自动校验 SHA-256，且**绝不覆盖**目标目录已填写的个人框架或 `*.local.md` 私密文件）：

```bash
# 查看所有内置平台目标路径（claude / codex / cursor / windsurf / antigravity / qoder / zcode / agents）
python conflux-skill/scripts/install_skill.py --list-targets

# 一键安装或安全更新到对应平台（示例：Claude Code / Antigravity / Cursor / Codex）
python conflux-skill/scripts/install_skill.py --target claude
python conflux-skill/scripts/install_skill.py --target antigravity
python conflux-skill/scripts/install_skill.py --dest "<自定义技能目录>/Conflux-skill"
```

也可以直接将 `conflux-skill/` 文件夹复制到对应平台的 `skills/` 目录下。硬钩子接入方法见 [`conflux-skill/hooks/README.md`](conflux-skill/hooks/README.md)。

## 仓库自检（零密钥、跨平台）

```bash
python conflux-skill/scripts/validate_skill.py
```

## 隐私与安全须知

`user-framework.md` 与 `framework-annotations.md` 在仓库中始终保持**空白模板**；填写后的个人画像属于高度私密数据（本仓库 `.gitignore` 已默认忽略 `*.local.md`、`DEPLOY_STATUS.md`、`CHANGELOG_DEV.md` 等私有文件）——**永远不要提交或分发填好的私人副本**。推送任何公开仓库前可运行 `python conflux-skill/scripts/desensitize_scan.py`。

## License

[MIT](LICENSE) © 2026 linyuan-ai1
