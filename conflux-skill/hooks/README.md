# Deterministic Hooks Guide (`hooks/` + `scripts/`)

`conflux-skill` uses a **Dual-Layer Enforcement Model** (`SKILL.md` §6):

1. **Soft Hooks (Prompt Layer)**: the 13 atomic Pre-Output Validation checks inside `SKILL.md`, compatible with every AI assistant out of the box.
2. **Hard Hooks (Deterministic Script Layer)**: zero-dependency Python 3 scripts under `../scripts/` wired into your AI coding platform's lifecycle hooks or Git hooks so critical gates cannot be skipped by model fatigue.

> **Important**: Replace `<SKILL_DIR>` in the JSON examples below with the confirmed absolute path to your installed `conflux-skill` directory (use forward slashes `/` in JSON even on Windows, e.g. `C:/Users/<username>/.claude/skills/Conflux-skill`).

## Available Gate Scripts

| Script | Lifecycle Stage | Enforces |
|---|---|---|
| `scripts/guard_dangerous_cmd.py` | `PreToolUse` (Shell / Bash) | C9, §9.3, §9.15, §10.3.5, §17.5.4 — intercepts blind `rm -rf`, `pkill`, `ufw enable` / `sshd_config` lockout risks, `git push --force`, remote `git push`, and destructive `DROP/TRUNCATE` DDL |
| `scripts/check_output_gates.py` | `Stop` (Before Final Reply) | C14 numbered prediction table + reply hint line; optional `--dev-turn` (C19 self-decided list) and `--tool-or-product` (§17.7 engineering-state block); guards `stop_hook_active` against infinite loops |
| `scripts/desensitize_scan.py` | Git `pre-commit` / `pre-push` or CLI | §10.3 — scans working tree, full Git history, commit metadata, and binary strings for credentials, personal user paths, public IPs, internal logs (`DEPLOY_STATUS.md`, `CHANGELOG_DEV.md`), and populated `user-framework.md` |
| `scripts/vault_sync.py` | On Rule Edit / Session Load | §14.4 — bidirectional SHA-256 comparison & sync with `<SkillVault>` using a strict rule-only allowlist |
| `scripts/validate_skill.py` | CI / Rule Maintenance | §14.1 / §18.5 — verifies zero broken `§X.Y` cross-references, file links, 5-column framework template schema, Python syntax, and §10.3 cleanliness |
| `scripts/check_artifact_location.py` | `PreToolUse` (Write / Edit) + end-of-task CLI | C22 / §10.6 — blocks file writes straight into the Desktop root, home root, Downloads, temp, or a drive root (and, when `ARTIFACT_HOME` is set, anything outside the task's home); `--sweep --since-minutes N` lists recent stray items in those folders. `ARTIFACT_ALLOW` whitelists explicit user paths / mandated locations |

## 1. Wiring into Claude Code

Merge [`claude-code.settings.example.json`](claude-code.settings.example.json) into `~/.claude/settings.json` (or project `.claude/settings.local.json`), replacing `<SKILL_DIR>` with your installed skill path.

## 2. Wiring into Cursor

Copy [`cursor.hooks.example.json`](cursor.hooks.example.json) to `.cursor/hooks.json` (or `~/.cursor/hooks.json`) and replace `<SKILL_DIR>`.

## 3. Wiring into Git (`pre-push` Desensitization Gate)

In any public-facing repository, install [`git-pre-push`](git-pre-push) as `.git/hooks/pre-push` (`chmod +x .git/hooks/pre-push` on macOS/Linux) and set `CONFLUX_SKILL_DIR` (or keep the skill in `~/.agents/skills/Conflux-skill`) so every `git push` automatically runs `desensitize_scan.py` first.
