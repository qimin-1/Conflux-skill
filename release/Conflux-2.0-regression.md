# Conflux 2.0.0 回归报告

2026-12-13 · Windows · Python 3.12.10 · 源码基线 `11106be`

**结论**　隔离候选版、写回后的开源仓库、解压后的源码包分别运行同一套 83 项离线用例，三次均为 83 通过、0 失败、0 跳过。独立安装包 47 个文件逐个比对内容，解压自检通过。下列数字按独立用例计，重复运行没有叠加。

## 1　原仓库结果

| 测试分组 | 通过 | 失败 |
|---|---:|---:|
| 安装、模板保护与双向同步 | 21 | 0 |
| 规则引用、加载档位与命令行 | 8 | 0 |
| 任务状态、证据与数字回复 | 9 | 0 |
| 评测评分与缺测处理 | 7 | 0 |
| 文件归位与工具事件 | 19 | 0 |
| 回复格式与 Stop 输入 | 13 | 0 |
| 升级兼容与结果失效 | 6 | 0 |
| **合计** | **83** | **0** |

- 原仓库结构与内容检查全部通过，检查 63 个工作树文件（含 release 下的 5 个文件）、读取 20 条 Git 提交元数据。此处仅说明现有扫描器结果，公开发布前仍需检查全部发布面。
- `git diff --check` 通过。另查 11 个新增文件，无行尾空格。相对 1.0.1，源码范围内修改 34 个已有文件，新增 11 个，未删除跟踪文件。
- 先前无 Git 副本里生成的 7 个 Python 编译缓存会触发路径告警。2.0 改为内存编译，干净分发副本通过自检。
- 另对 7 个上下文尺寸、15 个当前场景、15 个继承场景进行 1575 组组合检查，全部通过。逐组核对章节并集、文件存在性、去重结果及 50 万以上窗口全量读取计划。该测试覆盖计划计算，未模拟模型的实际注意力。
- 2.0 初版兼容性测试记录（本次文件归位修订沿用此记录）　用 `11106be` 的 1.0.1 分发文件建立临时副本，加入虚构个人数据。预览没有写入，升级后的规则与脚本和新包一致，三份个人文件哈希保持不变。再安装复制 0 个文件。

### 文件归位规则 C22

本次新增 11 条用例。这组共 19 条，覆盖中文目录、续做时工作目录变动、批量目标逐项判断、单个指定文件和指定目录的适用范围、只读任务、未知目标、工具输入与输出区分等。所有文件操作都使用模拟数据。检查脚本只判断声明的路径。实际应用需要接入对应工具，无法据此推断电脑上的所有写入都能被拦截。

## 2　复现与适用范围

在源码根目录用 `python -B -X utf8 conflux-skill/scripts/validate_skill.py` 运行全套测试。在独立安装包中用 `python -B -X utf8 scripts/validate_skill.py` 运行分发检查。测试数据保存在临时目录，未调用真实私人画像、部署或外部模型。

未实测 Linux、其他 Python 版本、Claude Code 或 Cursor 的实际事件接入。仓库已配置 Windows 和 Linux 上的 Python 3.10、3.11、3.12 持续集成矩阵。20 道真实智能体题和 6 道离线测试规格已分开保存。没有运行真实模型的新旧版多轮对照，不能由离线测试推断实际行为提高百分比。评分示例使用虚构记录。

## 3　文件核验

| 文件 | 文件数 | SHA-256 |
|---|---:|---|
| `conflux-skill-2.0.0.zip` | 47 | `25b0c1f1a8fdd2f17ddadcd484f69655c12afc5e6c09db58ae04e1e6a310cf03` |
| `conflux-skill-2.0.0-source.zip` | 58 | `68283092889655d3f7ec572a4f94526381040613514edadb42520265c2fd1cb9` |

## 4　用例明细

- 通过 · `DistributionTests.test_bad_target_type_blocks`
- 通过 · `DistributionTests.test_blank_detection_agrees`
- 通过 · `DistributionTests.test_both_directions_protect_personal_files`
- 通过 · `DistributionTests.test_changed_shipping_template_never_exported`
- 通过 · `DistributionTests.test_conflict_stops_batch`
- 通过 · `DistributionTests.test_idempotent_reinstall`
- 通过 · `DistributionTests.test_incomplete_distribution_stops_install`
- 通过 · `DistributionTests.test_install_only_lists_distribution`
- 通过 · `DistributionTests.test_install_preview`
- 通过 · `DistributionTests.test_missing_source`
- 通过 · `DistributionTests.test_modified_source_refused`
- 通过 · `DistributionTests.test_overlapping_targets_refused`
- 通过 · `DistributionTests.test_preserve_user_changes_and_private_copy`
- 通过 · `DistributionTests.test_presets`
- 通过 · `DistributionTests.test_preview_does_not_write`
- 通过 · `DistributionTests.test_protected_body_is_not_a_source`
- 通过 · `DistributionTests.test_reverse_sync_ordinary_change`
- 通过 · `DistributionTests.test_stale_copy_plan_refused`
- 通过 · `DistributionTests.test_standalone_validation_without_cache`
- 通过 · `DistributionTests.test_status_does_not_write`
- 通过 · `DistributionTests.test_template_only_update_never_overwrites_filled_s1`
- 通过 · `DocumentationTests.test_active_only`
- 通过 · `DocumentationTests.test_bad_labels`
- 通过 · `DocumentationTests.test_cli_evidence`
- 通过 · `DocumentationTests.test_cli_plan`
- 通过 · `DocumentationTests.test_cumulative_plans`
- 通过 · `DocumentationTests.test_documentation`
- 通过 · `DocumentationTests.test_hook_examples`
- 通过 · `DocumentationTests.test_window_boundaries`
- 通过 · `EvidenceTests.test_failure`
- 通过 · `EvidenceTests.test_invalid_event`
- 通过 · `EvidenceTests.test_invalid_goal`
- 通过 · `EvidenceTests.test_menu_context`
- 通过 · `EvidenceTests.test_missing`
- 通过 · `EvidenceTests.test_no_empty_success`
- 通过 · `EvidenceTests.test_pass`
- 通过 · `EvidenceTests.test_stale`
- 通过 · `EvidenceTests.test_wrong_observation`
- 通过 · `GraderTests.test_demo_is_not_a_release`
- 通过 · `GraderTests.test_duplicate_grade`
- 通过 · `GraderTests.test_invalid_marks`
- 通过 · `GraderTests.test_missing_evidence`
- 通过 · `GraderTests.test_no_runs`
- 通过 · `GraderTests.test_synthetic_complete_batch`
- 通过 · `GraderTests.test_violation`
- 通过 · `LocationTests.test_approved_directory_and_unrelated_folder`
- 通过 · `LocationTests.test_batch_checks_all_paths_even_after_first_match`
- 通过 · `LocationTests.test_benign_command_fixture`
- 通过 · `LocationTests.test_chinese`
- 通过 · `LocationTests.test_directory_cannot_be_used_as_file_exception`
- 通过 · `LocationTests.test_exact_file_exception_does_not_change_scope`
- 通过 · `LocationTests.test_explicit_file_only`
- 通过 · `LocationTests.test_file_hook_example_uses_strict`
- 通过 · `LocationTests.test_hook_cwd`
- 通过 · `LocationTests.test_hook_variants`
- 通过 · `LocationTests.test_nested_outputs_and_parent_escape`
- 通过 · `LocationTests.test_outside`
- 通过 · `LocationTests.test_read_only_task_never_creates_outputs`
- 通过 · `LocationTests.test_resume_pins_home_when_event_cwd_changes`
- 通过 · `LocationTests.test_strict_batch_unknown_target_rejected`
- 通过 · `LocationTests.test_strict_without_home_reports_unconfigured`
- 通过 · `LocationTests.test_sweep_only_reports_candidates`
- 通过 · `LocationTests.test_tool_outputs_exclude_input_only_paths`
- 通过 · `LocationTests.test_unknown_and_unconfigured`
- 通过 · `ReplyTests.test_blocked_may_be_reported`
- 通过 · `ReplyTests.test_dev_flags`
- 通过 · `ReplyTests.test_english_menu`
- 通过 · `ReplyTests.test_exact_and_patch`
- 通过 · `ReplyTests.test_full_and_public`
- 通过 · `ReplyTests.test_invalid_tables`
- 通过 · `ReplyTests.test_json_contract`
- 通过 · `ReplyTests.test_no_evidence_cannot_pass`
- 通过 · `ReplyTests.test_observation_adapter`
- 通过 · `ReplyTests.test_placeholder`
- 通过 · `ReplyTests.test_stop_empty_and_reentry`
- 通过 · `ReplyTests.test_stop_stdin`
- 通过 · `ReplyTests.test_transcript_fixture`
- 通过 · `UpgradeCompatibilityTests.test_catalog_identity`
- 通过 · `UpgradeCompatibilityTests.test_exact_user_format_wins_over_full_mode`
- 通过 · `UpgradeCompatibilityTests.test_existing_install_replaces_engine_preserves_other_files`
- 通过 · `UpgradeCompatibilityTests.test_legacy_invalid_transcript_rows_do_not_break_latest_text`
- 通过 · `UpgradeCompatibilityTests.test_release_file_scope`
- 通过 · `UpgradeCompatibilityTests.test_resume_keeps_completed_and_invalidates_changed_goal`

## 5　仓库变更清单

- 更新 · `.github/workflows/validate.yml`
- 更新 · `.gitignore`
- 更新 · `ARCHITECTURE.md`
- 更新 · `CONTRIBUTING.md`
- 更新 · `README.md`
- 更新 · `conflux-skill/README.md`
- 更新 · `conflux-skill/SKILL.md`
- 更新 · `conflux-skill/evals/scenarios.md`
- 更新 · `conflux-skill/framework-annotations.md`
- 更新 · `conflux-skill/hooks/README.md`
- 更新 · `conflux-skill/hooks/claude-code.settings.example.json`
- 更新 · `conflux-skill/hooks/cursor.hooks.example.json`
- 更新 · `conflux-skill/references/05-bug-root-cause.md`
- 更新 · `conflux-skill/references/06-code-self-test.md`
- 更新 · `conflux-skill/references/07-frontend-verify.md`
- 更新 · `conflux-skill/references/08-full-check.md`
- 更新 · `conflux-skill/references/09-server-deploy.md`
- 更新 · `conflux-skill/references/10-project-archives.md`
- 更新 · `conflux-skill/references/11-research-tech-selection.md`
- 更新 · `conflux-skill/references/12-deep-thinking.md`
- 更新 · `conflux-skill/references/13-subagent.md`
- 更新 · `conflux-skill/references/14-rule-maintenance.md`
- 更新 · `conflux-skill/references/16-prediction.md`
- 更新 · `conflux-skill/references/17-engineering-standards.md`
- 更新 · `conflux-skill/references/18-collaboration-readiness.md`
- 更新 · `conflux-skill/references/19-ai-app-engineering.md`
- 更新 · `conflux-skill/scripts/check_artifact_location.py`
- 更新 · `conflux-skill/scripts/check_output_gates.py`
- 更新 · `conflux-skill/scripts/install_skill.py`
- 更新 · `conflux-skill/scripts/validate_skill.py`
- 更新 · `conflux-skill/scripts/vault_sync.py`
- 更新 · `conflux-skill/templates/CHANGELOG_DEV.template.md`
- 更新 · `conflux-skill/templates/task-context.template.md`
- 更新 · `conflux-skill/user-framework.md`
- 新增 · `CHANGELOG.md`
- 新增 · `conflux-skill/evals/README.md`
- 新增 · `conflux-skill/evals/cases.jsonl`
- 新增 · `conflux-skill/evals/run.example.jsonl`
- 新增 · `conflux-skill/rules.json`
- 新增 · `conflux-skill/scripts/distribution.py`
- 新增 · `conflux-skill/scripts/score_evals.py`
- 新增 · `conflux-skill/scripts/task_state.py`
- 新增 · `conflux-skill/templates/observations.example.json`
- 新增 · `conflux-skill/templates/task.example.json`
- 新增 · `tests/test_conflux.py`
