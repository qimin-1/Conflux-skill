# working-rules-skill

> A complete "user working rules" skill for AI coding assistants: 22 core rules (C1–C22) + 13 scenario chapters, packaged for on-demand loading. Makes the AI verify before concluding, self-test before delivering, investigate before dangerous operations, build to an engineering standard scaled to the project — and, through a **frozen user framework** (evidence-backed goals / values / behavioral patterns, corrected only via a capped annotation layer), gradually grow from "say one, do one" into "say once, do a chain."

一套给 AI 编程助手用的「用户工作规则」技能：把需求确认、事实核验、改后自测、危险操作把关、服务器部署纪律、项目档案、技术选型、深度思考、工程规范（分层 / 模块 / 复用 / 质量门禁 / 工程配置，按项目分级）、冻结用户框架与意图预测（v3：引用框架预测+备注层修正，账本已退役）等规则打包成按需加载的技能文件。目标：让 AI 少猜、少漏、少越权、越用越懂你。

## 这套规则解决什么问题

| 常见翻车 | 对应规则 |
|---|---|
| AI 凭空猜测下结论 | C5 先查证再结论 |
| 改完不自测就交付（自己没跑过就给出去） | C6 + 第 6–8 章自测清单 |
| 修 bug 靠乱试，越修越多 | 第 5 章因果链 + 三振出局规则 |
| **改了配置但没生效，被误诊为上游/第三方问题** | **C19 配置读写路径审计（五问 + 不重启验证）** |
| 服务器误操作（盲杀进程、开防火墙自锁） | 第 9 章 + 附录 E 真实事故复盘（跨场景事故已迁到各自章节：配置切换→§6.9、明文密钥→§10.4、PPT 前端→§7.5-7.6） |
| 对话经验不留档，换个会话全部重问 | 第 10 章 §10.4 每轮对话自动存档（MANDATORY，输出前验证第 8 条钩子）+ DEPLOY_STATUS / CHANGELOG |
| 选型拍脑袋、不查资料 | 第 11 章六步选型流程 |
| AI 越权自作主张 | C16 预测必须经用户批准后才可执行 |
| 找文件/服务/代码凭印象匹配，单一路径就下"不存在"结论 | C20 系统内部搜索三铁律（穷尽空间 / 双路径交叉 / 失败归因+阳性对照） |
| 绕法被包装成"根治"、AI 自己定的细节没人知道 | C21 兜底透明 + 每单必附自决清单（决定了什么-为什么-影响-好不好改回） |
| 服务器上误碰网关/上游/sshd 等命脉资产 | 第 9 章 §9.16 受保护资产（只读诊断可，改动需显式指令；上游 Key 不得擅用测试） |
| 预测只记流水账、越记越不懂人 | C16 v3 冻结用户框架（user-framework.md）+ 偏差备注层（framework-annotations.md，§16.3），不再逐轮记账 |
| 规则写死个人服务、换环境就失效 | C15 自主探测当前环境的记忆/知识系统 |
| **验收逐项通过、结构上却已改不动：界面/业务/数据耦合、模块拆不开、没测试没 CI、构建不可复现、提交不管理** | **C22 工程规范 + 第 17 章（按 脚本/工具/产品 三级分档：分层 §17.1 / 模块 §17.2 / 复用 §17.3 / 质量门禁 §17.4 / 工程配置 §17.5 / 接手烂代码先搭安全网再绞杀式改造 §17.6 / 交付附工程状态行 §17.7，输出前验证第 10 条钩子）** |

## 目录结构

```
SKILL.md                 主文件：22 条核心规则 C1–C22 + 章节索引
references/
  05-bug-root-cause.md   Bug 根因诊断（因果链 + 科学调试）
  06-code-self-test.md   改后自测清单
  07-frontend-verify.md  前端真机验证
  08-full-check.md       五维全面检查
  09-server-deploy.md    服务器部署与运维（含数据库迁移清单、历史事故录）
  10-project-archives.md 项目档案与产物放置
  11-research-tech-selection.md 调研 / 找资源 / 技术选型
  12-deep-thinking.md    深度思考预算分级
  13-subagent.md         子智能体调用规则
  14-rule-maintenance.md 规则体系自身维护
  15-memory-banks.md     记忆/知识系统：通用探测流程 + 个人服务登记表（占位符模板）
  16-prediction.md       用户意图预测 v3：冻结框架 + 备注层协议 + 手动重蒸馏
  17-engineering-standards.md 工程规范：分层 / 模块 / 复用 / 质量门禁 / 工程配置 / 接手旧代码（按 脚本/工具/产品 三级分档）
  archive/
    16-prediction-v2.md  已退役的 v2 机制全文（账本+心智模型时代），仅供重蒸馏/审计时参考
user-framework.md        冻结用户框架【分发时空模板】——S身份快照/V价值观/P行为模式/W易误判点/T画像与红线/G已知未知，预测的唯一资产；AI 永不改本体
framework-annotations.md 备注层【分发时空模板】——框架唯一可写修正通道：每节点上限 3 条、累计计次 [n×]、≥3 = ⚠争议降级
```

> v2 时代的三件套（`predictions-ledger.md` / `predictions-archive/` / `user-model.md`）已于 2026-10-13 退役封印，并**移出技能包**——分发包不携带；v3 起预测资产是 `user-framework.md` 冻结框架 + 限额备注层。

## 安装

把整个文件夹放进你所用平台的技能目录，例如：

- **ZCode**：`~/.agents/skills/working-rules/`
- **CodeBuddy / Codex 等**：各自对应的 skills 目录

然后做三处个性化：

1. 打开 `SKILL.md` §2，把路径变量 `<Desktop>` / `<Documents>` / `<SystemPython>` 改成你机器上的实际值；
2. 如果你有自己的远程记忆库 / MCP 服务，按 `references/15-memory-banks.md` §15.2 登记表填入你自己的地址与凭证（见下方安全须知）；没有也没关系——C15 会自动探测当前平台自带的记忆/知识工具；
3. 【建议】把 C16 的要点（每轮预测出编号清单 + 框架路径 `user-framework.md`（预测引用节点 ID、偏差写 `framework-annotations.md` 备注）+ 完整方法指向 `references/16-prediction.md`）写进你平台的 always-on 指令文件（如 `AGENTS.md`）——技能没被触发的会话预测才不断档。

## 使用前必读（隐私 / 安全）

1. **`user-framework.md` 和 `framework-annotations.md` 分发时是空模板。** 正常使用中框架会沉淀你的目标、价值观、行为模式、红线等高度私密的个人数据（冻结本体 + 备注层修正）。将来你若分享/开源自己改过的副本，请务必把两者清空回模板。v2 时代的 `user-model.md` / `predictions-ledger.md` / `predictions-archive/` 已退役封印（2026-10-13）并移出技能包（2026-10-14）；若你的副本里还留着它们，同属私密数据，分发前请删除或清空。
2. **`references/15-memory-banks.md` 里全部是占位符**。真实的服务地址、令牌、密码只写在你本机的私有副本里，**永远不要提交到公开仓库**。
3. 第 10 章要求生成的 `DEPLOY_STATUS.md` / `CHANGELOG_DEV.md` 含服务器敏感信息——规则本身已要求这两个文件永不分发，请遵守。

## 语言说明

规则正文为英文（跨平台、跨模型兼容性最好）；涉及中文环境的约定（如聊天存档目录名，见 §2 的 `<ChatLogs>`）按原样保留，可自行本地化。

## License

[MIT](LICENSE) — 可自由使用、修改、商用，保留版权声明即可。
