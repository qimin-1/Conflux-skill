# Conflux 2.0 · AI 编程开发闭环

[English](README.en.md) · [Contributing](CONTRIBUTING.md) · [Architecture](ARCHITECTURE.md) · [Security](SECURITY.md)

面向 AI 编程助手的开源工作规则。保留 **26 条核心规则、15 个场景章节、17 项交付自检**。默认面向 **50 万 Token 上下文**，支持百万窗口和分阶段读取。公开分发版默认不积累个人画像。

## 从 1.0 升级

- **大窗口**　首次读取入口和 05–19 全部公开规则。读取范围和本次允许执行的动作分开。支持 128k 以下、128k 至不足 500k、500k 及以上三个档位。
- **执行结果**　分开记录目标、实际观察、任务版本、生效时点和未完成原因。中途改口时先撤销不再允许的步骤。
- **输出模式**　公开模式使用当前任务上下文。完整交互模式保留编号预测、详细复述与自决记录。要求 JSON、补丁或精确文本时优先遵守格式。旧用户想继续每轮编号建议，可明确启用 full 并同步配置可选停止钩子。
- **更新保护**　安装与同步共享经过审核的文件清单，跳过已填写和未知格式的个人模板。升级不迁移个人数据，不自动改宿主设置，不清理未知文件。建议先用 `--dry-run` 预览。安装目录名保留 `Conflux-skill`，技能声明名为 `conflux-ai-devloop`。

[使用说明](conflux-skill/README.md) · [回归评测](conflux-skill/evals/README.md) · [版本记录](CHANGELOG.md)

## 文件放在哪里

同一项目或任务产生的文件统一放在所属目录下，按用途使用子目录。继续任务时沿用原目录。单独指定的保存位置只适用于指定的文件。详见 [C22 文件归位说明](conflux-skill/README.md#文件归位)。

## 核心能力

- **C1–C26 核心规则**：先答后做与门禁消歧（C1/C2）、先查证再结论（C5）、改后必自测（C6）、危险操作先侦查（C9）、配置读写路径审计与不重启热验证（C17）、系统内部搜索三铁律（C18）、兜底透明 + 自决清单（C19）、按项目分级的工程规范（C20）、**多人与开源协作就绪设计（C21，告别“只适合单人+AI 开发、别人想一起协作就得推倒重写”）**、**产物归位（C22：过程中产生的所有文件只放在同一个项目/任务文件夹里，不再散落桌面和各处）**、**全链路孤立代码双向清理与共享保护（C23：删前端同步清独占后端死代码、删后端同步清前端废按钮，绝不误伤共用逻辑）**、**规模感知子代理编排（C24：大项目整体检查派 ≥3 只读子代理按文档章节/模块分片核验、并发自适应限流、整体耦合代码库单写主控监督且三次失败主代理亲自接管、独立任务按并发力并行）**、**第一人称真实用户体验走查（C25：把自己当真实用户逐一操作体验所有大小功能，有问题当场修通，交付附真实体验评价与可选完善建议）**、**真实意图与预期效果达成门禁（C26：“无 Bug ≠ 已做好”，用真实场景核验做出的东西确实达到用户想要的效果才算完成）**。
- **15 个广谱中性场景章节（`05–19`）**：覆盖 Bug 根因科学诊断、全链路改后自测（含超时/幂等/并发取消/UTF-8/UTC/精确金额）、真浏览器前端验证与 UI 设计底线、五维全面体检、服务器运维与在线数据库迁移演进、公开暴露面全历史脱敏门禁、技术选型与防幻觉包供应链核验、深度思考预算、子代理分级保护、规则金库同步、记忆系统探测、意图预测与冷启动引导、工程规范、**多人开源协作架构与无密钥本地启动（第 18 章）**、**AI/LLM/Agent 应用安全与熔断工程（第 19 章）**。
- **软硬双层钩子架构（`SKILL.md` §6 + `scripts/` + `hooks/`）**：除了 17 项原子化输出前自检清单 + 标准回复输出骨架（§7），自带零依赖 Python 硬钩子脚本（`Stop` 回复门禁校验、`PreToolUse` 高危命令拦截与乱放文件拦截、Git `pre-push` 全历史脱敏扫描、SHA-256 规则金库同步与跨引用自检）。
- **v4 意图预测与恢复**　根据任务阶段判断待办和建议。冻结框架、有限备注与冷启动流程继续可用，长期记录要求独立授权。数字回复仅绑定当前有效菜单。

完整说明与平台配置见 [`conflux-skill/README.md`](conflux-skill/README.md)，共建规范见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

## 目录结构

```text
tests/                        离线回归测试（仅源码仓库）
conflux-skill/
  rules.json                  稳定规则名、旧版映射与章节清单
  SKILL.md                    主入口，执行时机表（含 50 万上下文档位） + C1–C26 + 17项输出门禁 + 标准输出骨架
  user-framework.md           冻结用户框架【5列空白模板】（私密使用建议复制为 user-framework.local.md）
  framework-annotations.md    框架备注层【空白模板】（私密使用建议复制为 framework-annotations.local.md）
  references/                 15 个场景章节（05–19）
  scripts/                    零依赖确定性门禁与工具脚本（输出校验/高危拦截/文件归位检查/脱敏扫描/金库同步/自检/安装）
  hooks/                      Claude Code / Cursor / Git pre-push 硬钩子即插即用配置
  templates/                  项目标准模板（ARCHITECTURE / CONTRIBUTING / DEPLOY_STATUS / CHANGELOG_DEV 等）
  evals/                      15 大核心场景走查、24 道智能体行为题、6 道脚本测试规格
  LICENSE                     MIT
```

## 一键安装（支持主流 AI 编程工具）

运行内置安装器（自动校验 SHA-256，且**绝不覆盖**目标目录已填写的个人框架或 `*.local.md` 私密文件）：

```bash
# 查看所有内置平台目标路径（claude / codex / cursor / windsurf / antigravity / qoder / zcode / agents）
python conflux-skill/scripts/install_skill.py --list-targets

# 先预览已有安装目录的变化
python conflux-skill/scripts/install_skill.py --target claude --dry-run

# 一键安装或安全更新到对应平台（示例：Claude Code / Antigravity / Cursor / Codex）
python conflux-skill/scripts/install_skill.py --target claude
python conflux-skill/scripts/install_skill.py --target antigravity
python conflux-skill/scripts/install_skill.py --dest "<自定义技能目录>/Conflux-skill"
```

全新安装也可以复制已核验的分发包，更新已有目录请使用安装器。硬钩子接入方法见 [`conflux-skill/hooks/README.md`](conflux-skill/hooks/README.md)。

## 仓库自检（零密钥、跨平台）

```bash
python -B -X utf8 conflux-skill/scripts/validate_skill.py
```

## 隐私与安全须知

`user-framework.md` 与 `framework-annotations.md` 在仓库中始终保持**空白模板**；填写后的个人画像属于高度私密数据（本仓库 `.gitignore` 已默认忽略 `*.local.md`、`DEPLOY_STATUS.md`、`CHANGELOG_DEV.md` 等私有文件）——**永远不要提交或分发填好的私人副本**。推送任何公开仓库前可运行 `python conflux-skill/scripts/desensitize_scan.py`。

## License

[MIT](LICENSE) © 2026 linyuan-ai1
