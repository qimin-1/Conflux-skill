# Architecture of the skill package

This document explains how the rule package is put together, so a contributor can
change one part without breaking another. It is the map; the rules themselves
live in `conflux-skill/`.

## Layout

```
SKILL.md                        entry: tiers, core rules C1–C24, chapter index, pre-output checks
references/05…19                one scenario chapter per concern
templates/                      document skeletons (DEPLOY_STATUS, CHANGELOG_DEV, ARCHITECTURE, …)
scripts/                        zero-dependency Python enforcement and helper scripts
hooks/                          platform hook configs that call those scripts
evals/scenarios.md              regression scenarios for rule changes
user-framework.md               FROZEN user model, shipped EMPTY
framework-annotations.md        the only writable layer over the framework, shipped EMPTY
```

Three zones with different edit rules:

| Zone | What it is | Edit rule |
|---|---|---|
| `SKILL.md` + `references/` | the rules | change deliberately; deduplicate first (`§14.1`) |
| `scripts/` + `hooks/` | deterministic enforcement | must stay zero-dependency and offline |
| `templates/` + `evals/` | copyable artifacts and regression scenarios | must stay generic and empty of personal data |

## Why two layers of enforcement

A rule that only exists as prose is read once and then forgotten. Use two complementary mechanisms where the host can observe an event:

- **Soft hook** — a numbered check in `SKILL.md`'s Pre-Output Validation section,
  which the model runs mentally before replying.
- **Hard hook** — a script in `scripts/`, wired through `hooks/`, which checks the event only when it is installed, configured and supplied the necessary data.

The pairing exists because prose-only rules die silently. A real example: the
per-turn chat-log archive rule was present in prose from 2026-08-21 and did not
execute for seven and a half weeks, because nothing checked it. It was fixed by
adding a numbered pre-output check backed by a script — not by writing the rule
more emphatically.

## How a rule is added

1. **Check for overlap first.** Search `C1–C24` and `references/05…19` for an
   existing rule covering the same ground. Adding a near-duplicate degrades the
   whole system: two rules that almost agree produce inconsistent behaviour and
   are impossible to audit. Merge into the home chapter instead.
2. **Decide the carrier.** An every-turn behaviour belongs in `SKILL.md` as a
   `C#` rule. A scenario procedure belongs in its reference chapter. If the rule
   can be checked mechanically, also add a script and a pre-output item.
3. **Keep it neutral.** Express the underlying engineering invariant, not the
   specifics of one machine, one vendor or one framework. A rule that only makes
   sense with a particular deployment is not a general rule.
4. **Add a regression scenario.** `evals/scenarios.md` describes the situation a
   rule exists to catch. A rule without a scenario cannot be verified when
   someone later edits it.

## Why the framework is frozen and separate

`user-framework.md` is a model of a specific person, built from evidence. It is
not a set of instructions for the AI. The two are deliberately in different files
for two reasons:

- **Editing rules and editing the model are different operations.** Rules are
  normative (what the AI should do); the framework is descriptive (what the user
  is like, and therefore what they will do next). Mixing them turns a context-
  specific preference into a global directive, which over-constrains the model.
- **The framework is intimate personal data.** A distributed copy carries an
  empty template. A filled copy belongs in a git-ignored `*.local.md`, and is
  corrected only through `framework-annotations.md`, which has a capped size.

Re-distillation of the framework happens only when the owner orders it. The AI
never proposes it — a process that proposes its own maintenance expands without
bound.

## Scripts

All scripts are zero-dependency Python 3.10+ so they run on any contributor's
machine with no install step:

| Script | Purpose |
|---|---|
| `validate_skill.py` | one command: cross-references, cited paths exist, templates blank, scripts compile |
| `desensitize_scan.py` | content-class scan over a working tree, full Git history, commit metadata and binaries |
| `guard_dangerous_cmd.py` | interception point for destructive shell commands |
| `check_output_gates.py` | the pre-output check as an executable gate |
| `vault_sync.py` | bidirectional SHA-256 sync between the package and a private vault |
| `install_skill.py` | install into a platform's skill directory |

None of them may contain a real hostname, credential or personal path. A gate
that hardcodes the list it checks against becomes the leak it is meant to
prevent; real patterns go in an untracked private file.

## The validation contract

`python conflux-skill/scripts/validate_skill.py` passing is the definition of a
valid change. It asserts:

1. No broken `§X.Y` cross-reference across `SKILL.md` and `references/05…19`.
2. Every relative path cited in `SKILL.md` exists on disk.
3. `user-framework.md` and `framework-annotations.md` are still blank templates.
4. Every script in `scripts/` compiles.
5. The repository scanner completes its configured checks. Manual review of other publication surfaces is separate.
6. Catalog, scenario labels, distribution membership, hooks and offline regression tests agree.

## Conflux 2.0

`rules.json` binds stable names to current IDs and chapter files. A previous mapping identifies pre-1.0.1 meanings. `scripts/task_state.py` selects the read set separately from actions, correlates task goals and observations, and resolves numeric selections only within a live menu. `scripts/distribution.py` owns file membership and plans for installation and vault synchronization. `scripts/check_artifact_location.py` separates scoped decisions from an advisory candidate sweep. `scripts/score_evals.py` scores independent, redacted evaluations. Tests live outside the installed package. See `conflux-skill/evals/README.md`.

If a change requires breaking one of these, the change is wrong, not the check.
