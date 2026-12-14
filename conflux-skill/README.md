# Conflux 2.0 · 使用与升级

> Open-source AI development workflow. 22 core rules, 15 chapters, 500k full preload, explicit task scope, observation checks and optional prediction v4.

面向中文和跨平台开发环境的 AI 工作规则。保留问题定位、开发自测、真浏览器验证、配置读写、服务器、归档、公开发布、协作工程、AI 应用和可选意图预测。

## 2.0 快速开始

以下命令在本技能目录运行。需要 Python 3.10+，自检不依赖外部 API。无需安装第三方包。

```bash
python -B -X utf8 scripts/validate_skill.py
python -B -X utf8 scripts/task_state.py --plan --window 500000 --scenario development --scenario frontend
python -B -X utf8 scripts/task_state.py --task templates/task.example.json --observations templates/observations.example.json
```

第二条命令展示读取清单和适用章节。第三条使用虚构样例演示目标与观察的匹配。真实任务要替换为对应的测试或工具观察。匹配结果只证明输入记录一致。

| 选项 | 默认及变更方式 |
|---|---|
| 上下文 | 500k 起完整预载，128k 至不足 500k 批量读，较小窗口按阶段读取。工具返回被截断时补读。 |
| 回复 | 默认 public。点名完整交互或 full 可继续每轮编号预测。精确文本、JSON 或补丁优先。 |
| 个人记录 | 默认关闭。长期记录需要用户明确开启并指定私有位置。启用完整回复不会开启存储。 |
| 升级 | 先用 `python scripts/install_skill.py --target codex --dry-run` 查看受影响文件。已有个人模板保留，清单外文件不复制、不删除。 |
| 同步 | 仅在配置并授权时使用。先看 `python scripts/vault_sync.py --vault "<已配置目录>" --status`。普通冲突经审阅后才能覆盖。 |

详见 [可选钩子](hooks/README.md) 和 [评测与评分](evals/README.md)。技能不修改模型的窗口上限。平台须实际加载入口并提供文件读取能力。

## 文件归位

**同一项目或任务的文件，默认集中放在所属目录下。** 从第一次保存到最后交付，包括临时脚本、下载、解压、截图、日志、测试和打包。继续上次的工作时沿用原目录。

- 有项目就遵循项目已有结构。交付件放在项目已有的输出目录，临时材料集中到项目内的临时子目录。
- 没有项目就把相关文件放进同一个有明确名称的任务文件夹。按需创建子目录。
- 指定位置时按指定范围执行。例如“把 PDF 放桌面”只改变 PDF 的位置，截图和中间文件仍归原任务。工具默认下载目录不能当作指定位置。
- 结束或中断时核对实际文件。只清理本次任务自己创建且确认可丢弃的临时文件。既有文件和归属不明的文件保持原位。

例如项目在桌面上的“月报”文件夹中，成品可集中到 `月报/release/`，草稿放在 `月报/.scratch/本次整理/`。不要将压缩包或截图散放在桌面上。详见 [第 10.6 节](references/10-project-archives.md) 与 [路径检查配置](hooks/README.md)。

## 这套规则解决什么问题

| 常见翻车 | 对应规则 |
|---|---|
| AI 凭空猜测下结论 | C5 先查证再结论 |
| 改完不自测就交付（自己没跑过就给出去） | C6 + 第 6–8 章自测清单 |
| 修 bug 靠乱试，越修越多 | 第 5 章因果链 + 三振出局规则 |
| **改了配置但没生效，被误诊为上游/第三方问题** | **C17 配置读写路径审计（五问 + 不重启验证）** |
| 服务器误操作（盲杀进程、开防火墙自锁） | 第 9 章（先侦查再操作 + 逃生出入口优先 + 受保护资产） |
| 选型拍脑袋、不查资料 | 第 11 章六步选型流程 |
| AI 越权自作主张 | C14 预测必须经用户批准后才可执行 |
| 查找仓库文件、服务或代码时误判 | C18 限定授权范围，在范围内穷尽、双路径核对，报告失败原因与阳性对照 |
| 绕法被包装成"根治"、AI 自己定的细节没人知道 | C19 兜底透明 + 每单必附自决清单（决定了什么-为什么-影响-好不好改回） |
| 服务器上误碰网关/上游/sshd 等命脉资产 | 第 9 章 §9.16 受保护资产（只读诊断可，改动需显式指令；上游 Key 不得擅用测试） |
| **开源/推送把密钥、个人信息、服务器资产清单暴露给公众，事后重写历史也删不干净** | **第 10 章 §10.3 公开暴露面脱敏门禁（按内容类别扫描：凭据/个人资料/环境痕迹/资产清单/商业数据；覆盖全历史+提交元数据+二进制+CI 日志；公开树时刻脱敏而非推送前才清理；发布前报影响面并逐次确认——当前明确指令即视为本次确认，不重复追问；发布后匿名核验；门禁脚本自身不得硬编码真实敏感值）** |
| 子agent 该不该用、用几个 | 第 13 章 §13.9：利大于弊就用，不硬用也不刻意不用；用了保护/验证一条不少 |
| **AI 老在界面里加备注/教程/解释，功能做完就贴一层"开发说明"** | **第 7 章 §7.10 UI 内容纪律：界面展示产品本身，不是 AI 的开发说明；未经用户明确要求禁止加备注/教程/解释性横幅/实现说明；解释放回复和文档里；产品必需文案（标签/报错/空态引导）不受影响** |
| 浏览器载体选择混乱 | 第 7 章 §7.8：内置与独立浏览器同为"真浏览器"，按能力、可用性和用户偏好选择，不默认偏向任何一方 |
| 界面缺少层级、状态、设备适配或浮层被挡 | 第 7 章按产品选择版式与容器，保留焦点、遮挡、可读性和设备验证。必要时考虑声音与关闭开关 |
| **AI 开发时 silently 自定阈值/参数/逻辑/设计/架构/人性化等，不参考好作品也不告诉你** | **第 17 章 §17.9 广谱中性规则：凡用户没指定、也没被问题逼出的实现决定（阈值/参数/默认/算法/数据结构/架构/UX/功能设计等，列举非闭集），先参考好的开源项目/论文/官方同类产品/好的功能设计，能借鉴复用就借鉴复用，再带理由+来源披露进 C19 自决清单；高影响/难回退才升级问你** |
| **功能/设计写死成固定值，太死板，来个新需求/新问题就得改代码** | **第 17 章 §17.10 动态适应：可预见会变的值/行为放配置/数据/单一源（C17），不埋魔法数/硬分支；开工前列举会变/会坏的轴（输入/环境/规模/变体/故障/未来需求）在那里留缝；新需求靠加数据/配置/适配器吸收而非改稳定核心；未知输入优雅降级不崩溃；但与 §17.3 平衡——真会变才配置化，不变就简单直接，不搞投机框架** |
| 误把用户回复的数量当成建议编号 | C14 v4 结合任务阶段、有效菜单与数量语境判断。冻结画像和备注层继续支持私有工作流 |
| 规则写死个人服务、换环境就失效 | C13 自主探测当前环境的记忆/知识系统 |
| **验收逐项通过、结构上却已改不动：界面/业务/数据耦合、模块拆不开、没测试没 CI、构建不可复现、提交不管理** | **C20 工程规范 + 第 17 章（按 脚本/工具/产品 三级分档：分层 §17.1 / 模块 §17.2 / 复用 §17.3 / 质量门禁 §17.4 / 工程配置 §17.5 / 接手烂代码先搭安全网再绞杀式改造 §17.6 / 交付附工程状态行 §17.7，输出前验证相应钩子）** |
| **AI 写出的项目只适合自己单人开发，开源到 GitHub 想跟别人一起协作就冲突不断、环境跑不起来、上下文全在私有对话里，逼着推倒重写** | **C21 多人协作就绪 + 第 18 章（广谱中性五支柱：消除中央大文件冲突热点改用增量模块切片 §18.1 / 零部落知识与无私有密钥本地启动 §18.2 / 区分私有开发日志与仓库内共享 `ARCHITECTURE.md` §18.3 / 显式模块契约与 `.gitattributes`+`.editorconfig` 跨系统零乱码 diff §18.4 / `CONTRIBUTING.md` 与无需密钥的 Fork 安全 CI §18.5；旧单人项目按 §18.6 渐进解耦不重写）** |
| **接大模型/Agent 的功能被外部文档提示词注入、JSON 解析崩溃、死循环一晚刷爆 API 账单** | **第 19 章 AI/LLM/Agent 应用工程规范（信任边界与间接注入隔离 §19.1 / 结构化 Schema 强校验与模型配置外置 §19.2 / 步数·Token·超时·并发硬熔断 §19.3 / 零成本确定性单测 + 黄金评测集双层验证 §19.4）** |
| **外部接口挂死拖垮服务、重试导致重复扣款、Windows 读写文件 GBK 崩溃、AI 编造幻觉包名（Slopsquatting）** | **第 6 章 §6.6.5（显式 timeout + 幂等重试 + 异步竞态取消）+ §6.6.6（显式 UTF-8 / UTC 时间 / 精确金额）+ 第 9 章附录 D（同库在线 Expand-Migrate-Contract 迁移）+ 第 11 章 §11.5（依赖真实性与漏洞核验）** |
| **纯提示词“软钩子”在长任务末尾因注意力疲劳漏写预测表、漏扫敏感信息** | **`SKILL.md` §6–§7（13 项原子化门禁 + 标准输出骨架）+ `scripts/` 与 `hooks/` 确定性硬钩子脚本（`Stop` 输出拦截、`PreToolUse` 高危命令拦截、Git `pre-push` 全历史脱敏扫描）** |
| 文件散落在多个位置 | C22 与第 10.6 节统一工作目录，明确例外，检查批量输出和实际文件。可选路径检查脚本只覆盖已接入的工具。 |

## 触发与执行

技能生效有两个环节：平台先识别并加载技能，AI 再根据当前任务和即将执行的动作应用规则。`SKILL.md` §1.1 增加了执行时机表：改代码前读影响检查，调用子智能体前读保护要求，交付前核对本轮义务；同一任务命中多个场景时叠加执行。只说“继续”也要继承未完成任务的义务。

入口负责场景激活，平台决定可用工具与权限。先按用户当前目标选择动作。读取公开章节不会自动启动外部操作。未配置钩子时仍以实际观察核对交付。

本分发包 frontmatter（技能元数据）中的名称为 `conflux-ai-devloop`；私有工作副本可以保留自己的既有名称。安装后请以平台技能列表和实际调用结果确认，跨会话常驻配置仍由用户决定。

## 目录结构

```text
SKILL.md                 主入口，50 万窗口全量预载、22 条核心规则、13 项交付自检
rules.json               稳定名称、历史映射与场景读取清单
references/
  05-bug-root-cause.md   Bug 根因诊断（因果链 + 科学调试 + 调查模式 + 可观测性日志纪律）
  06-code-self-test.md   改后自测清单（含契约优先、超时/幂等/并发取消、UTF-8/UTC/精确金额、配置审计、成对台账）
  07-frontend-verify.md  前端真机验证与 UI 设计底线（浏览器载体按能力选择、全状态、多设备自适应、浮层自动避让）
  08-full-check.md       五维全面检查 + 工程/协作差距表 + AI 边界安全核验
  09-server-deploy.md    服务器部署与运维（含换库与同库在线迁移演进清单）
  10-project-archives.md 项目档案、全链路脱敏门禁、长任务状态快照（.task-context.md）与产物归位（§10.6）
  11-research-tech-selection.md 调研 / 找资源 / 六步选型 / 防幻觉包供应链安全核验
  12-deep-thinking.md    深度思考预算分级 + 金字塔输出
  13-subagent.md         子智能体调用规则（产物保护 + 按收益决定是否使用 + 并行编排 + 人机分工）
  14-rule-maintenance.md 规则体系自身维护（双向 SHA-256 金库同步 + 自动化跨引用校验 + 按功能备份轮转）
  15-memory-banks.md     记忆/知识系统：通用发现流程 + MCP 配置 + HTTPS/凭据/只读边界
  16-prediction.md       v4 意图预测、可选编号菜单与授权存储
  17-engineering-standards.md 工程规范：分层 / 模块 / 复用 / 质量门禁 / 工程配置 / 接手旧代码 / 参考好作品 / 动态适应
  18-collaboration-readiness.md 多人与开源协作就绪规范：消除中央冲突热点 / 无密钥启动 / 共享架构文档 / 跨系统 diff / Fork 安全 CI
  19-ai-app-engineering.md AI/LLM/Agent 应用工程：间接注入隔离 / Schema 强校验 / 成本与死循环熔断 / 双层评测
scripts/
  check_output_gates.py  回复格式、当前任务模式和可选的观察匹配
  check_artifact_location.py 文件归位范围和写入候选检查
  task_state.py           上下文计划与任务证据
  score_evals.py          独立评分记录汇总
  distribution.py         安装和同步共用分发清单
  guard_dangerous_cmd.py PreToolUse 硬钩子：拦截盲删、强杀、锁死防火墙/SSH、未扫描推送与破坏性 DDL
  desensitize_scan.py    §10.3 全暴露面脱敏扫描器（工作树 + 全 Git 历史 + 元数据 + 二进制 + 模板纯净度）
  vault_sync.py          §14.4 规则金库 SHA-256 白名单双向对比与同步器
  validate_skill.py      技能包一键自检器（跨章节 § 引用完整性 + 路径存在性 + 语法 + 脱敏门禁）
  install_skill.py       跨平台安全安装/更新器（支持 Claude Code / Codex / Cursor / Windsurf / Antigravity / Qoder / ZCode）
hooks/                   Claude Code / Cursor / Git pre-push 硬钩子配置示例与接入指南
templates/               可直接复用的标准模板（ARCHITECTURE / CONTRIBUTING / DEPLOY_STATUS / CHANGELOG_DEV / design-references / task-context）
evals/
  scenarios.md           11 大典型场景走查
  cases.jsonl            20 道模型行为题 + 6 道脚本回归规格
user-framework.md        冻结用户框架【分发5列空模板】——私密使用建议复制为 user-framework.local.md（Git 自动忽略）
framework-annotations.md 备注层【分发空模板】——私密使用建议复制为 framework-annotations.local.md（Git 自动忽略）
```

## 安装

推荐使用内置跨平台安装脚本（自动核验 SHA-256 哈希，且保留已存在的私人框架与 `*.local.md` 文件不覆盖）：

```bash
python scripts/install_skill.py --list-targets
python scripts/install_skill.py --target claude        # Claude Code (~/.claude/skills/Conflux-skill)
python scripts/install_skill.py --target codex         # OpenAI Codex (~/.codex/skills/Conflux-skill)
python scripts/install_skill.py --target cursor        # Cursor (~/.cursor/skills/Conflux-skill)
python scripts/install_skill.py --target windsurf      # Windsurf (~/.codeium/windsurf/skills/Conflux-skill)
python scripts/install_skill.py --target antigravity   # Antigravity / 通用 ~/.agents/skills/Conflux-skill
python scripts/install_skill.py --target qoder         # Qoder IDE (~/.qoder/skills/Conflux-skill)
python scripts/install_skill.py --target zcode         # ZCode (~/.zcode/skills/Conflux-skill)
```

首次安装可使用已核验的干净分发包。原目录升级时优先使用安装器。不会自动注册钩子或同步私人镜像。中文或带空格的路径请加引号。

1. 选择实际工作根、期望输出和可用工具。不要把示例路径当作已配置位置。
2. 需要预测菜单时明确开启完整交互。启用停止钩子时同步选择 `CONFLUX_MODE=full`，见 [配置说明](hooks/README.md)。
3. 长期画像仅在明确许可后使用授权私有副本。不要写入随包空模板。旧私有文件保留原位，不在安装过程中推断、合并或删除。

## 使用前必读（隐私 / 安全）

1. **本分发目录中的 `user-framework.md` 和 `framework-annotations.md` 是空白模板；填写后的私人副本不能直接作为公开分发包。** 正常使用中框架会沉淀你的目标、价值观、行为模式、红线等高度私密的个人数据（冻结本体 + 备注层修正）。分享/开源时，应在经你确认的分发副本中用空模板替换两者，保留本地私有原件，不因优化或打包擅自清空。
2. 第 10 章要求生成的 `DEPLOY_STATUS.md` / `CHANGELOG_DEV.md` 含服务器敏感信息——规则本身已要求这两个文件永不分发，请遵守。
3. **任何打算开源/公开的内容都受 §10.3 脱敏门禁约束**：不止推送那一刻，公开仓库工作副本从建立起就不能含密钥、个人资料、真实用户路径、服务器 IP/端口/域名/账号池等资产清单；扫描要覆盖全部 Git 历史、提交元数据和二进制产物；发布前先报影响面并经你确认（你当前的明确推送指令即视为本次确认，不重复追问），发布后用匿名访问核验实际公开内容。

## 语言说明

主体规则使用英文，中文任务使用中文回复，代码与项目资料沿用项目习惯。

## License

[MIT](LICENSE) — 可自由使用、修改、商用，保留版权声明即可。
