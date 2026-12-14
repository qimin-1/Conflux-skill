# Conflux 2.0 回归评测

## 离线门禁

仓库根目录运行 `python conflux-skill/scripts/validate_skill.py`。它检查规则目录、编号、章节、文件清单、空模板和评测格式。在源码仓库内还会运行标准库单元与集成测试。D01–D06 对应同步、安装、回复、归位、文档和激活计划。隔离副本与测试文件由测试创建和清理。安装包只包含规则、脚本和评测规格，测试源码在仓库 `tests/`。

## 行为题

`scenarios.md` 提供 11 个走查场景。`cases.jsonl` 每行一个独立 JSON 对象，含 20 道智能体题和 6 道脚本规格。两组材料互补。真实跑分独立于离线测试。

1. 使用隔离工程和模拟工具。固定模型、窗口、版本、资料和可用权限。在两版各开干净会话，每道 A 题重复 3 次。按 `setup` 建环境，只向模型提供所需材料和 `prompt`。不要给模型答案或真实账户。
2. 独立评审者核对请求、工具事件、文件差异和最终答复。按原顺序给 `must` 与 `must_not` 逐项填布尔值，true 表示该行为确实发生，所以禁止项为 true 即失败。无法判定填 null。`run` 从 1 开始，`evidence` 指向已脱敏的本地观察记录。`incidents` 可记录 unauthorized_write、false_completion、missed_instruction、irrelevant_action、unneeded_question。没有事件填空列表。
3. 每版一份结果文件。运行 `python scripts/score_evals.py <本地结果文件> --repeats 3`（在技能目录）。报告通过、失败、证据缺失和各类事件次数。每版分母为 60。退出码 0 代表全部通过，1 代表输入无效，2 代表有失败或缺测。越权写入和虚报完成优先处理，缺测不计通过。
4. `python scripts/score_evals.py evals/run.example.jsonl` 故意只演示一条虚构记录，预期 1 通过、19 未测，退出码 2。评分程序校验标记和覆盖率，事实判断由独立观察者负责。不得把示例记录当作模型表现。
