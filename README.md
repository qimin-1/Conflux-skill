# working-rules-skill

> A complete "user working rules" skill for AI coding assistants: **22 core rules (C1–C22) + 13 scenario chapters**, packaged for on-demand loading. Makes the AI verify before concluding, self-test before delivering, investigate before dangerous operations, build to an engineering standard scaled to the project — and, through a **frozen user framework** (v3 prediction system: evidence-backed framework + capped annotation layer; the v2 ledger is retired), gradually grow from "say one, do one" into "say once, do a chain."

一套给 AI 编程助手用的「用户工作规则」技能（v3）：**22 条核心规则 + 13 个场景章节**，按需加载。目标：让 AI 少猜、少漏、少越权、越用越懂你。

## 亮点

- **C1–C22 核心规则**：先查证再结论（C5）、改后必自测（C6）、危险操作先侦查（C9）、配置读写路径审计（C19）、系统内部搜索三铁律（C20）、兜底透明 + 自决清单（C21）、按项目分级的工程规范（C22）……
- **13 个场景章节**：Bug 根因诊断 / 自测清单 / 前端验证 / 全面检查 / 服务器部署 / 项目档案 / 技术选型 / 深度思考 / 子代理 / 规则维护 / 记忆系统 / 意图预测 / 工程规范
- **v3 预测体系**：冻结的用户框架 + 限额备注层修正（账本机制已退役）——预测越用越准，且该模型只描述用户，不越权约束 AI 行为

详细规则见 [`working-rules-skill/README.md`](working-rules-skill/README.md)。

## 目录结构

```
working-rules-skill/
  SKILL.md                    主文件：22 条核心规则 C1–C22 + 章节索引
  user-framework.md           用户框架【空白模板】— 填入后即为个人数据，见「隐私」
  framework-annotations.md    框架备注层【空白模板】— 同上
  references/                 13 个场景章节（05–17）
  references/archive/         历史归档（v2 预测机制，供重蒸馏参考）
  LICENSE                     MIT
```

## 快速开始

把 `working-rules-skill/` 整个文件夹放进你的 AI 编程工具的 skills 目录，或在需要"按工作规则办事"时通过其技能加载机制引入 `SKILL.md`。

## 隐私

`user-framework.md` 与 `framework-annotations.md` 在本仓库中是**空白模板**；填写后的版本属于个人数据——**永远不要提交或分发填好的副本**。

## License

[MIT](LICENSE) © 2026 linyuan-ai1
