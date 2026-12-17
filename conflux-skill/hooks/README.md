# Deterministic Hooks Guide (`hooks/` + `scripts/`)

`conflux-skill` uses a **Dual-Layer Enforcement Model** (`SKILL.md` §6):

1. **Soft checks** · Review the 17 applicable checks in the entry file. The host must load the skill first.
2. **Optional scripts** · Configure supported platform events explicitly. Test with synthetic input on the installed host. Examples do not prove live registration or event compatibility.

> **Important**: Replace `<SKILL_DIR>` in the JSON examples below with the confirmed absolute path to your installed `conflux-skill` directory (use forward slashes `/` in JSON even on Windows, e.g. `C:/Users/<username>/.claude/skills/Conflux-skill`).

## Available Gate Scripts

| Script | Lifecycle Stage | Enforces |
|---|---|---|
| `scripts/guard_dangerous_cmd.py` | `PreToolUse` (Shell / Bash) | C9, §9.3, §9.15, §10.3.5, §17.5.4 — intercepts blind `rm -rf`, `pkill`, `ufw enable` / `sshd_config` lockout risks, `git push --force`, remote `git push`, and destructive `DROP/TRUNCATE` DDL |
| `scripts/check_output_gates.py` | Stop | Per-task format, optional C14 full menu and C19 / §17.7 development sections, independently reported observation coverage |
| `scripts/desensitize_scan.py` | Git or CLI | Repository checks. Review final artifacts, ignored files, history and other exposure surfaces separately before sharing. |
| `scripts/vault_sync.py` | Explicit maintenance | Read-only status followed by approved copies. Unmanaged paths stay untouched. |
| `scripts/validate_skill.py` | CI / Rule Maintenance | §14.1 / §18.5 — verifies zero broken `§X.Y` cross-references, file links, 5-column framework template schema, Python syntax, and §10.3 cleanliness |
| `scripts/check_artifact_location.py` | Write / Edit | Optional scoped file checks. A sweep reports candidates only. It does not establish ownership. |

## 1. Wiring into Claude Code

Set the current task folder per section 5 before enabling strict file checks. Merge [`claude-code.settings.example.json`](claude-code.settings.example.json) into `~/.claude/settings.json` (or project `.claude/settings.local.json`), replacing `<SKILL_DIR>` with your installed skill path.

## 2. Wiring into Cursor

Copy [`cursor.hooks.example.json`](cursor.hooks.example.json) to `.cursor/hooks.json` (or `~/.cursor/hooks.json`) and replace `<SKILL_DIR>`.

## 3. Wiring into Git (`pre-push` Desensitization Gate)

In any public-facing repository, install [`git-pre-push`](git-pre-push) as `.git/hooks/pre-push` (`chmod +x .git/hooks/pre-push` on macOS/Linux) and set `CONFLUX_SKILL_DIR` (or keep the skill in `~/.agents/skills/Conflux-skill`) so every `git push` automatically runs `desensitize_scan.py` first.

## 4. Version 2 modes and evidence

Use Python 3.10+ in UTF-8 mode. Supply configuration per task. Avoid a stale session-wide task path.

- **CONFLUX_MODE** or `--mode` accepts `public` (default), `full` (C14 table and localized hint), `json` (single JSON value), `patch` (patch prefix), or `exact` (nonempty text, host checks the exact contract). Priority is command line, environment, task, public. Match this setting to the current user request. A plain Stop payload cannot infer a private user contract.
- **CONFLUX_TASK** / `--task` and **CONFLUX_OBSERVATIONS** / `--observations` point to task-local JSON files. Their shapes are illustrated in `templates/task.example.json` and `templates/observations.example.json`. `changed` denotes a code edit. It activates C19, and the tool/product tiers add §17.7. Manual flags `--dev-turn` and `--tool-or-product` still work.
- Run `python -B -X utf8 scripts/check_output_gates.py --file reply.md --mode public --task task.local.json --observations observations.local.json --json` from the package. Keep task artifacts inside an authorized private directory and use absolute file arguments. The JSON report separates mode, format issues and recorded evidence. No records means `not_configured`. A recorded pass with missing, stale or mismatched observations fails. Honest partial reports can pass the formatting check. Add `--require-pass` at a completion gate only. Missing Stop text or recursive re-entry is reported as skipped, never verified. Standalone CLI input should use `--file` or `--text`.
- Accept observations from the test runner or independent reviewer only. The matcher cannot certify provenance, analyze claim semantics or prove a live action from text alone. No adapter installed means the agent must check the real tool results. Do not use example records for production acceptance.
- **File placement (C22)** requires a confirmed task folder for strict writes. See the setup below before enabling the file hook.
- Inputs differ by host. Keep the user's existing hooks, verify the path and interpreter, and test a benign operation before relying on enforcement. No hook is installed by the package installer.


## 5. File placement with C22

The Claude Code file-hook example uses `--strict`. Before enabling it, supply the confirmed absolute project or task folder via `ARTIFACT_HOME` in the task process, or add an absolute `artifact_home` field to the existing trusted JSON task file selected by `CONFLUX_TASK` or `--task`. Reuse that value on resume. Clear task-specific settings when switching projects. A configured read-only task blocks writes. The checker reads the task file without creating one. For the folder, `--home` takes priority over `ARTIFACT_HOME`, then `artifact_home` in the task file.

From the skill directory, replace placeholders with real absolute locations before use.

```text
python -B -X utf8 scripts/check_artifact_location.py --strict --home "<project>" --path "release/report.pdf" --path ".scratch/report/preview.png" --json
python -B -X utf8 scripts/check_artifact_location.py --strict --home "<project>" --path "<requested-file>" --allow-file "<requested-file>" --path "release/report.zip"
```

Use a one-call `--allow-file` for an exact output. Only when the user assigned a whole directory, use `--allow` or a task-scoped `ARTIFACT_ALLOW` (OS path separator). Never use a broad desktop or home exception to accommodate one PDF. Relative CLI paths resolve against the task folder. A hook's absolute `cwd` resolves its relative inputs without changing the task folder.

The checker accepts `file_path`, `path`, `notebook_path`, `file_paths`, `paths` and explicit output fields such as `output_path`, `output_dir`, `save_path`, `destination_path`, `screenshot_path`, `download_path`, `output_paths` or `outputs`. Use explicit output fields for all targets when a tool mixes inputs and outputs. The JSON result includes per-path decisions. Any blocked target rejects the batch. Strict mode also rejects unknown or unconfigured destinations. Without strict mode these two states are advisory.

The script checks declared paths only. It cannot intercept unnamed shell side effects or an unconnected browser. Configure each producer and verify actual results. The Cursor example covers shell and Stop events only. A sweep lists candidates without moving or deleting files.
