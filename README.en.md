# Conflux 2.0 · Open AI Coding Workflow

[简体中文](README.md) · [Contributing](CONTRIBUTING.md) · [Architecture](ARCHITECTURE.md) · [Security](SECURITY.md)

Open-source working rules for AI coding assistants. Keeps **26 core rules, 15 scenario chapters, 17 delivery self-checks**. Designed for a **500k-token context** by default, with million-token windows and staged loading supported. The public distribution does not accumulate a personal profile by default.

## Upgrading from 1.0

- **Large windows** — On first use, load the entry and all public rules in 05–19. What is read is kept separate from what this task is allowed to execute. Three tiers: below 128k, 128k to under 500k, and 500k and above.
- **Execution records** — Track goal, actual observations, task version, effective time and unfinished reason separately. When the request changes mid-way, first revoke steps no longer allowed.
- **Output modes** — Public mode uses the current task context. Full interaction mode keeps numbered predictions, detailed restatement and the self-decided record. When JSON, a patch or exact text is requested, obey the format first. Users who want the old per-turn numbered suggestions can explicitly enable `full` and configure the optional stop hook.
- **Update protection** — Install and sync share a reviewed file list, skipping filled-in and unknown-format personal templates. Upgrades do not migrate personal data, do not change host settings, and do not clean unknown files. Use `--dry-run` to preview. The install directory keeps the name `Conflux-skill`; the declared skill name is `conflux-ai-devloop`.

[Usage guide](conflux-skill/README.md) · [Regression evaluation](conflux-skill/evals/README.md) · [Changelog](CHANGELOG.md)

## Where files go

Files produced by the same project or task go under that task's directory, using subdirectories by purpose. Continuing a task reuses the original directory. An explicitly named save location applies only to the specified files. See [C22 artifact location](conflux-skill/README.md#文件归位).

## Core capabilities

- **C1–C26 core rules**: answer first and gate disambiguation (C1/C2), verify before concluding (C5), self-test after every change (C6), investigate before risky operations (C9), configuration read/write path audit with live (no-restart) verification (C17), three iron laws of internal search (C18), fallback transparency + self-decided list (C19), tiered engineering standards (C20), **multi-contributor and open-source collaboration readiness (C21 — no more "only works for one person + AI; anyone else means a rewrite")**, **artifact placement (C22 — every file produced goes in one project/task folder, never scattered across the desktop)**, **full-chain orphan code pruning with shared-code protection (C23 — deleting a frontend also removes its exclusively-owned backend dead code; deleting a backend also removes orphan frontend controls; shared logic is never harmed)**, **scale-aware subagent orchestration (C24 — large-project overall checks dispatch ≥3 read-only subagents sharded by doc chapter/module; concurrency adapts to capacity; coupled codebases have one supervised writer and the main AI takes over after three failures; independent tasks run in parallel within capacity)**, **first-person real-user experience walkthrough (C25 — operate every big and small feature as a real user, fix friction on the spot, and deliver with an honest experience review and optional suggestions)**, **intent and desired-effect completion gate (C26 — "no bugs ≠ done": verify with realistic scenarios that the result actually achieves what the user wanted)**.
- **15 broad, neutral scenario chapters (`05–19`)**: scientific bug root-cause diagnosis, full-chain post-change self-test (incl. timeouts/idempotency/async cancellation/UTF-8/UTC/exact money), real-browser frontend verification and UI design floor, five-dimension comprehensive check, server operations and live database migration evolution, public-exposure full-history desensitization gate, technology selection and anti-hallucination supply-chain verification, deep-thinking budget, tiered subagent protection, rule-vault sync, memory-system discovery, intent prediction and cold-start bootstrap, engineering standards, **multi-contributor open-source collaboration architecture and secret-free local bootstrap (chapter 18)**, **AI/LLM/agent application security and circuit-breaker engineering (chapter 19)**.
- **Soft + hard dual hook layer (`SKILL.md` §6 + `scripts/` + `hooks/`)**: besides the 17-item atomic pre-output self-check list + canonical reply skeleton (§7), ships zero-dependency Python hard-hook scripts (`Stop` reply-gate validation, `PreToolUse` high-risk command and misplaced-file interception, Git `pre-push` full-history desensitization scan, SHA-256 rule-vault sync and cross-reference self-check).
- **v4 intent prediction and recovery** — judge pending work and suggestions from the task stage. Frozen framework, bounded annotations and cold-start flow remain available; long-term storage requires separate authorization. Number replies bind only to the current valid menu.

For the full guide and platform configuration see [`conflux-skill/README.md`](conflux-skill/README.md); for collaboration rules see [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Repository layout

```text
tests/                        Offline regression tests (source repo only)
conflux-skill/
  rules.json                  Stable rule names, legacy mapping and chapter list
  SKILL.md                    Entry, execution-timing table (including 500k tiers) + C1–C26 + 17 pre-output checks + canonical reply skeleton
  user-framework.md           Frozen user framework [5-column blank template] (copy to user-framework.local.md for private use)
  framework-annotations.md    Framework annotation layer [blank template] (copy to framework-annotations.local.md for private use)
  references/                 15 scenario chapters (05–19)
  scripts/                    Zero-dependency deterministic gates and tools (output check / high-risk intercept / artifact-location check / desensitization scan / vault sync / validate / install)
  hooks/                      Ready-to-use Claude Code / Cursor / Git pre-push hard-hook configs
  templates/                  Standard project templates (ARCHITECTURE / CONTRIBUTING / DEPLOY_STATUS / CHANGELOG_DEV etc.)
  evals/                      15 core scenario walkthroughs, 24 agent behavior cases, 6 script test specs
  LICENSE                     MIT
```

## One-click install (mainstream AI coding tools)

Run the built-in installer (it verifies SHA-256 and **never overwrites** a filled-in personal framework or `*.local.md` private file in the target directory):

```bash
# list all built-in platform target paths (claude / codex / cursor / windsurf / antigravity / qoder / zcode / agents)
python conflux-skill/scripts/install_skill.py --list-targets

# preview changes to an existing install directory
python conflux-skill/scripts/install_skill.py --target claude --dry-run

# one-click install or safe update for a platform (e.g. Claude Code / Antigravity / Cursor / Codex)
python conflux-skill/scripts/install_skill.py --target claude
python conflux-skill/scripts/install_skill.py --target antigravity
python conflux-skill/scripts/install_skill.py --dest "<custom skill dir>/Conflux-skill"
```

For a fresh install you can also copy the verified distribution package; for updating an existing directory use the installer. Hook setup is in [`conflux-skill/hooks/README.md`](conflux-skill/hooks/README.md).

## Repository self-check (no keys, cross-platform)

```bash
python -B -X utf8 conflux-skill/scripts/validate_skill.py
```

## Privacy and security notes

`user-framework.md` and `framework-annotations.md` always remain **blank templates** in the repository; a filled-in personal profile is highly private data (the `.gitignore` already ignores `*.local.md`, `DEPLOY_STATUS.md`, `CHANGELOG_DEV.md` and similar private files) — **never commit or distribute a filled-in private copy**. Before pushing any public repository you can run `python conflux-skill/scripts/desensitize_scan.py`.

## License

[MIT](LICENSE) © 2026 linyuan-ai1
