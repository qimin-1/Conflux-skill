# conflux-skill

> A complete "user working rules" skill for AI coding assistants: **22 core rules (C1–C22) + 15 scenario chapters (05–19) + deterministic hard-hook scripts + project templates**, packaged for both **1M-context batch preloading** and **on-demand loading**. Makes the AI verify before concluding, self-test before delivering, investigate before dangerous operations, build to a project-scaled engineering and **multi-contributor collaboration standard** — and, through a **frozen user framework** (evidence-backed goals / values / behavioral patterns, corrected only via a capped annotation layer), gradually grow from "say one, do one" into "say once, do a chain."

一套给 AI 编程助手用的「用户工作规则」技能：**22 条核心规则（C1–C22）+ 15 个场景章节（05–19）+ 可执行确定性硬钩子脚本 + 标准模板库**。把需求确认、事实核验、改后自测、危险操作把关、服务器部署纪律、项目档案与全链路脱敏、技术选型与供应链防投毒、深度思考、工程规范（分层 / 模块 / 复用 / 质量门禁 / 工程配置）、**多人与开源协作就绪规范（C21 + 第 18 章：并行零冲突切片 / 无密钥跨平台启动 / 共享架构文档 / 跨系统换行与契约规范 / Fork 安全 CI）**、**AI/LLM/Agent 应用工程规范（第 19 章）**、冻结用户框架与意图预测（v3）完整打包。目标：让 AI 少猜、少漏、少越权、写出的代码别人拉下来就能一起协作开发、并且越用越懂你。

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
| 找文件/服务/代码凭印象匹配，单一路径就下"不存在"结论 | C18 系统内部搜索三铁律（穷尽空间 / 双路径交叉 / 失败归因+阳性对照） |
| 绕法被包装成"根治"、AI 自己定的细节没人知道 | C19 兜底透明 + 每单必附自决清单（决定了什么-为什么-影响-好不好改回） |
| 服务器上误碰网关/上游/sshd 等命脉资产 | 第 9 章 §9.16 受保护资产（只读诊断可，改动需显式指令；上游 Key 不得擅用测试） |
| **开源/推送把密钥、个人信息、服务器资产清单暴露给公众，事后重写历史也删不干净** | **第 10 章 §10.3 公开暴露面脱敏门禁（按内容类别扫描：凭据/个人资料/环境痕迹/资产清单/商业数据；覆盖全历史+提交元数据+二进制+CI 日志；公开树时刻脱敏而非推送前才清理；发布前报影响面并逐次确认——当前明确指令即视为本次确认，不重复追问；发布后匿名核验；门禁脚本自身不得硬编码真实敏感值）** |
| 子agent 该不该用、用几个 | 第 13 章 §13.9：利大于弊就用，不硬用也不刻意不用；用了保护/验证一条不少 |
| **AI 老在界面里加备注/教程/解释，功能做完就贴一层"开发说明"** | **第 7 章 §7.10 UI 内容纪律：界面展示产品本身，不是 AI 的开发说明；未经用户明确要求禁止加备注/教程/解释性横幅/实现说明；解释放回复和文档里；产品必需文案（标签/报错/空态引导）不受影响** |
| 浏览器载体选择混乱 | 第 7 章 §7.8：内置与独立浏览器同为"真浏览器"，按能力、可用性和用户偏好选择，不默认偏向任何一方 |
| **前端做得简陋：纯文字不包卡片、弹窗被旁边卡片遮住/不自动躲避、没动效没音效没全状态** | **第 7 章 §7.7 设计质量底线（七大类基线：视觉基底/布局容器/交互动效/多感官反馈/全状态/多场景适配/细节质感；内容必须卡片包裹；音效须考虑且带全局开关；AI 要有自己的审美，按 §17.9 参考好设计）+ §7.11 浮层层级与碰撞躲避（portal 脱离遮挡上下文 + z-index 标度 + 锚定浮层自动翻转/位移不被遮，真机验证）** |
| **AI 开发时 silently 自定阈值/参数/逻辑/设计/架构/人性化等，不参考好作品也不告诉你** | **第 17 章 §17.9 广谱中性规则：凡用户没指定、也没被问题逼出的实现决定（阈值/参数/默认/算法/数据结构/架构/UX/功能设计等，列举非闭集），先参考好的开源项目/论文/官方同类产品/好的功能设计，能借鉴复用就借鉴复用，再带理由+来源披露进 C19 自决清单；高影响/难回退才升级问你** |
| **功能/设计写死成固定值，太死板，来个新需求/新问题就得改代码** | **第 17 章 §17.10 动态适应：可预见会变的值/行为放配置/数据/单一源（C17），不埋魔法数/硬分支；开工前列举会变/会坏的轴（输入/环境/规模/变体/故障/未来需求）在那里留缝；新需求靠加数据/配置/适配器吸收而非改稳定核心；未知输入优雅降级不崩溃；但与 §17.3 平衡——真会变才配置化，不变就简单直接，不搞投机框架** |
| 预测只记流水账、越记越不懂人 | C14 v3 冻结用户框架（user-framework.md）+ 偏差备注层（framework-annotations.md，§16.3），不再逐轮记账 |
| 规则写死个人服务、换环境就失效 | C13 自主探测当前环境的记忆/知识系统 |
| **验收逐项通过、结构上却已改不动：界面/业务/数据耦合、模块拆不开、没测试没 CI、构建不可复现、提交不管理** | **C20 工程规范 + 第 17 章（按 脚本/工具/产品 三级分档：分层 §17.1 / 模块 §17.2 / 复用 §17.3 / 质量门禁 §17.4 / 工程配置 §17.5 / 接手烂代码先搭安全网再绞杀式改造 §17.6 / 交付附工程状态行 §17.7，输出前验证相应钩子）** |
| **AI 写出的项目只适合自己单人开发，开源到 GitHub 想跟别人一起协作就冲突不断、环境跑不起来、上下文全在私有对话里，逼着推倒重写** | **C21 多人协作就绪 + 第 18 章（广谱中性五支柱：消除中央大文件冲突热点改用增量模块切片 §18.1 / 零部落知识与无私有密钥本地启动 §18.2 / 区分私有开发日志与仓库内共享 `ARCHITECTURE.md` §18.3 / 显式模块契约与 `.gitattributes`+`.editorconfig` 跨系统零乱码 diff §18.4 / `CONTRIBUTING.md` 与无需密钥的 Fork 安全 CI §18.5；旧单人项目按 §18.6 渐进解耦不重写）** |
| **接大模型/Agent 的功能被外部文档提示词注入、JSON 解析崩溃、死循环一晚刷爆 API 账单** | **第 19 章 AI/LLM/Agent 应用工程规范（信任边界与间接注入隔离 §19.1 / 结构化 Schema 强校验与模型配置外置 §19.2 / 步数·Token·超时·并发硬熔断 §19.3 / 零成本确定性单测 + 黄金评测集双层验证 §19.4）** |
| **外部接口挂死拖垮服务、重试导致重复扣款、Windows 读写文件 GBK 崩溃、AI 编造幻觉包名（Slopsquatting）** | **第 6 章 §6.6.5（显式 timeout + 幂等重试 + 异步竞态取消）+ §6.6.6（显式 UTF-8 / UTC 时间 / 精确金额）+ 第 9 章附录 D（同库在线 Expand-Migrate-Contract 迁移）+ 第 11 章 §11.5（依赖真实性与漏洞核验）** |
| **纯提示词“软钩子”在长任务末尾因注意力疲劳漏写预测表、漏扫敏感信息** | **`SKILL.md` §6–§7（13 项原子化门禁 + 标准输出骨架）+ `scripts/` 与 `hooks/` 确定性硬钩子脚本（`Stop` 输出拦截、`PreToolUse` 高危命令拦截、Git `pre-push` 全历史脱敏扫描）** |
| **AI 干活时产生的文件（代码、文档、截图、下载、压缩包、备份、临时脚本……）到处乱放，桌面越来越乱，还出现 `xxx-fixed.zip`、`xxx-audit-日期` 这种副本** | **C22 产物归位 + 第 10 章 §10.6（动手写第一个文件前先定“家”：用户指定的路径 > 当前项目目录 > 为本任务建一个专用文件夹 > 软件必须的固定位置；不默认往桌面/用户目录/下载/临时目录放；工具显式指定输出目录；子代理继承同一个家；不建副本；临时文件用完清理；每次报告文件清单；你已有的文件不擅自动）+ `scripts/check_artifact_location.py` 硬钩子拦截乱放与收尾扫描** |

## 触发与执行

技能生效有两个环节：平台先识别并加载技能，AI 再根据当前任务和即将执行的动作应用规则。`SKILL.md` §1.1 增加了执行时机表：改代码前读影响检查，调用子智能体前读保护要求，交付前核对本轮义务；同一任务命中多个场景时叠加执行。只说“继续”也要继承未完成任务的义务。

22 条核心规则和 15 个现行章节均保留；每轮预测、自审及既有确认要求未取消。入口说明“规则生效”不等于参考文件已自动读入，引用到的章节仍需实际读取。技能内写着“每轮执行”或“钩子”，不代表平台已经安装自动执行机制。

本分发包 frontmatter（技能元数据）中的名称为 `conflux-ai-devloop`；私有工作副本可以保留自己的既有名称。安装后请以平台技能列表和实际调用结果确认，跨会话常驻配置仍由用户决定。

## 目录结构

```text
SKILL.md                 主文件：执行时机表(含百万上下文批量预载档位) + C1–C22 + 13项输出门禁 + 标准输出骨架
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
  16-prediction.md       用户意图预测 v3：5列冻结框架 + 备注层协议 + v0->v1 新用户冷启动引导 + 多语言表头
  17-engineering-standards.md 工程规范：分层 / 模块 / 复用 / 质量门禁 / 工程配置 / 接手旧代码 / 参考好作品 / 动态适应
  18-collaboration-readiness.md 多人与开源协作就绪规范：消除中央冲突热点 / 无密钥启动 / 共享架构文档 / 跨系统 diff / Fork 安全 CI
  19-ai-app-engineering.md AI/LLM/Agent 应用工程：间接注入隔离 / Schema 强校验 / 成本与死循环熔断 / 双层评测
scripts/
  check_output_gates.py  Stop 硬钩子：强校验 C14 预测表、C19 自决清单、§17.7 工程状态行
  guard_dangerous_cmd.py PreToolUse 硬钩子：拦截盲删、强杀、锁死防火墙/SSH、未扫描推送与破坏性 DDL
  desensitize_scan.py    §10.3 全暴露面脱敏扫描器（工作树 + 全 Git 历史 + 元数据 + 二进制 + 模板纯净度）
  vault_sync.py          §14.4 规则金库 SHA-256 白名单双向对比与同步器
  validate_skill.py      技能包一键自检器（跨章节 § 引用完整性 + 路径存在性 + 语法 + 脱敏门禁）
  install_skill.py       跨平台安全安装/更新器（支持 Claude Code / Codex / Cursor / Windsurf / Antigravity / Qoder / ZCode）
hooks/                   Claude Code / Cursor / Git pre-push 硬钩子配置示例与接入指南
templates/               可直接复用的标准模板（ARCHITECTURE / CONTRIBUTING / DEPLOY_STATUS / CHANGELOG_DEV / design-references / task-context）
evals/
  scenarios.md           10 大典型场景回归验证集（§14.1）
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

或手动把整个 `conflux-skill` 文件夹放进对应平台的技能目录。若希望启用确定性硬钩子（`PreToolUse` 高危拦截 + `Stop` 回复门禁 + Git `pre-push` 脱敏门禁），请参考 [`hooks/README.md`](hooks/README.md)。

然后做三处个性化：

1. 打开 `SKILL.md` §2，确认 `<Desktop>` / `<Documents>` / `<SkillVault>` 对应的实际路径；
2. 若在 Git 克隆目录内使用个人预测框架，将 `user-framework.md`、`framework-annotations.md` 分别复制为同目录下的 `.local.md` 副本填写（已被 `.gitignore` 忽略，AI 优先读取 `.local.md`，彻底杜绝误提交个人隐私）；
3. 【建议】把 C14 的要点写进你平台的 always-on 指令文件（如 `AGENTS.md` / `CLAUDE.md`），并按需挂载 `hooks/` 中的 `Stop` 硬钩子——即使未显式点名技能的会话预测也不断档。

## 使用前必读（隐私 / 安全）

1. **本分发目录中的 `user-framework.md` 和 `framework-annotations.md` 是空白模板；填写后的私人副本不能直接作为公开分发包。** 正常使用中框架会沉淀你的目标、价值观、行为模式、红线等高度私密的个人数据（冻结本体 + 备注层修正）。分享/开源时，应在经你确认的分发副本中用空模板替换两者，保留本地私有原件，不因优化或打包擅自清空。
2. 第 10 章要求生成的 `DEPLOY_STATUS.md` / `CHANGELOG_DEV.md` 含服务器敏感信息——规则本身已要求这两个文件永不分发，请遵守。
3. **任何打算开源/公开的内容都受 §10.3 脱敏门禁约束**：不止推送那一刻，公开仓库工作副本从建立起就不能含密钥、个人资料、真实用户路径、服务器 IP/端口/域名/账号池等资产清单；扫描要覆盖全部 Git 历史、提交元数据和二进制产物；发布前先报影响面并经你确认（你当前的明确推送指令即视为本次确认，不重复追问），发布后用匿名访问核验实际公开内容。

## 语言说明

规则正文为英文（跨平台、跨模型兼容性最好）；中文环境相关的名称与约定按原样保留，可自行本地化。

## License

[MIT](LICENSE) — 可自由使用、修改、商用，保留版权声明即可。
