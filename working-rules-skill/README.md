# working-rules-skill

> A complete "user working rules" skill for AI coding assistants: 16 core rules (C1–C16) + 12 scenario chapters, packaged for on-demand loading. Makes the AI verify before concluding, self-test before delivering, investigate before dangerous operations — and gradually grow from "say one, do one" into "say once, do a chain."

一套给 AI 编程助手用的「用户工作规则」技能：把需求确认、事实核验、改后自测、危险操作把关、服务器部署纪律、项目档案、技术选型、深度思考、用户意图预测校准等规则打包成按需加载的技能文件。目标：让 AI 少猜、少漏、少越权。

## 这套规则解决什么问题

| 常见翻车 | 对应规则 |
|---|---|
| AI 凭空猜测下结论 | C5 先查证再结论 |
| 改完不自测就交付，用户被迫当测试员 | C6 + 第 6–8 章自测清单 |
| 修 bug 靠乱试，越修越多 | 第 5 章因果链 + 三振出局规则 |
| 服务器误操作（盲杀进程、开防火墙自锁） | 第 9 章 + 附录 E 真实事故复盘 |
| 对话经验不留档，换个会话全部重问 | 第 10 章 DEPLOY_STATUS / CHANGELOG / 对话记录 |
| 选型拍脑袋、不查资料 | 第 11 章六步选型流程 |
| AI 越权自作主张 | C16 预测必须经用户批准后才可执行 |

## 目录结构

```
SKILL.md                 主文件：16 条核心规则 C1–C16 + 章节索引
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
  15-memory-banks.md     记忆库（MCP）配置模板（占位符版）
  16-prediction.md       用户意图预测与账本校准
predictions-ledger.md    预测账本【空模板】
```

## 安装

把整个文件夹放进你所用平台的技能目录，例如：

- **ZCode**：`~/.agents/skills/working-rules/`
- **CodeBuddy / Codex 等**：各自对应的 skills 目录

然后做两处个性化：

1. 打开 `SKILL.md` §2，把路径变量 `<Desktop>` / `<Documents>` / `<SystemPython>` 改成你机器上的实际值；
2. 如果你有自己的记忆库 / MCP 服务，按 `references/15-memory-banks.md` 的模板填入你自己的地址与凭证（见下方安全须知）。

## 使用前必读（隐私 / 安全）

1. **`predictions-ledger.md` 是空模板。** 正常使用中它会逐轮累积你个人的习惯数据（预测、校准、模式）。将来你若分享/开源自己改过的副本，请务必像本仓库一样把账本清空回模板。
2. **`references/15-memory-banks.md` 里全部是占位符**。真实的服务地址、令牌、密码只写在你本机的私有副本里，**永远不要提交到公开仓库**。
3. 第 10 章要求生成的 `DEPLOY_STATUS.md` / `CHANGELOG_DEV.md` 含服务器敏感信息——规则本身已要求这两个文件永不分发，请遵守。

## 语言说明

规则正文为英文（跨平台、跨模型兼容性最好）；涉及中文环境的约定（如 `项目对话` 文件夹名）按原样保留，可自行本地化。

## License

[MIT](LICENSE) — 可自由使用、修改、商用，保留版权声明即可。
