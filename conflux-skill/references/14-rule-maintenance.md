# 14. Maintenance of the Rule System Itself

This chapter governs "the act of changing the rules" itself. Rule-vault location: `<SkillVault>` (`<SkillVault>` per SKILL.md §2; a full-package mirror on the Desktop — see 14.4 for the sync flow).

## 14.1 Dedup check before changing [SITUATIONAL]

When the user asks to add a rule, first check for overlap with existing rules:

- **Exact duplicate** → tell the user; do not write it again
- **Partial overlap** → tell the user where it overlaps; merge
- **Check across chapters**: a new rule may overlap C1–C22 or chapters 5–17; the dedup scope is this entire skill

**For whole-skill optimization**:
- Read the entire supplied package before judging it: entry file, current chapters, installation notes, active rule text and historical rule text. Distinguish current rules from retired procedures and personal data; do not activate the target skill's operational commands merely because you are reading it as editing material. Private frameworks, annotations, ledgers, and personal historical data are NOT an implicit prerequisite for ordinary rule maintenance: reading or mining them requires the separate re-distillation or private-audit authorization stated in chapter 16. Report which scope was actually reviewed rather than implying private material was audited without authorization.
- **Preserve C1–C23**, their intended safeguards, existing chapter coverage (`05`–`19`), and meaningful examples. Token reduction or fewer rules is not an optimization goal by itself. Organization, trigger visibility, accurate references, and executable ordering are the goals unless the user asks otherwise.
- Separate mechanical corrections from decisions that change meaning. A typo, stale reference, or a missing navigation pointer to an existing obligation may be corrected within an authorized edit. Conflicting defaults, changed thresholds, scope reductions, altered confirmation requirements, and changed personal-data handling require an explanation and the user's decision first.
- For each changed rule, check its **trigger → prerequisite → action → completion evidence → blocker/exception** against its core-rule pointer, chapter, index, and output checklist. A mention in the index is not proof that the rule fires at the right time.
- Validate before and after with concrete scenarios (`evals/scenarios.md`), including a short "continue", a combined task, a blocked tool, and a task where the rule does not apply, plus running `python scripts/validate_skill.py` to confirm zero broken cross-references or template leaks. Distinguish static text checks, manual scenario walkthroughs, and actual agent execution; never label text matching or an existing artifact as a measured trigger success.
- Keep personal framework data and retired archives unchanged unless the user explicitly authorizes those changes. Updating a supplied backup directory does not prove an installed copy was synchronized or loaded; report the actual edit target and separately report any authorized synchronization.

## 14.2 Report after every change [SITUATIONAL]

After modifying, report two things:

1. **The user's original request** (verbatim)
2. **The rule content actually written** (which chapter, which item)

If anything was condensed, rephrased, or merged, explain what changed and why.

## 14.3 Deciding where a new rule goes [HIGH PRIORITY]

| Nature of the new rule | Destination |
|---|---|
| Holds every turn, cheap to execute | SKILL.md core rules, with a new C number |
| Holds only in specific scenarios | The matching references file; if the scenario fits no existing structure, create a new reference file |
| Long checklists, templates, incident records | An appendix, with a one-line index in the matching reference file |

**The test**: only if the rule must execute even when "the user asks a one-line casual question" does it belong in the core; otherwise it goes to its specialty chapter. Every core addition raises the fixed per-invocation cost (caching softens this, but the core is the cache's hot path — keeping it lean still pays).

## 14.4 Back up via bidirectional compare-and-merge (package-mirror vault) [MANDATORY]

> If you do not use git, the rule vault is kept as a **full-package mirror** with per-file bidirectional compare-and-merge. This trades version history for a no-tooling workflow; to stay safe, always compare before overwriting and never skip the diff. (Upgraded from the legacy single-file `SKILL.md` backup so changes under `references/`, `templates/`, `scripts/`, `hooks/`, and `evals/` are tracked together.)

- **Vault location (fixed)**: `<SkillVault>` — a mirror of the rule package: `SKILL.md` + the active `references/` rule files (`05`–`19`), historical rule text, blank `templates/`, `scripts/`, `hooks/`, and `evals/` that contain no personal data
- **Explicitly EXCLUDED from the vault**: filled `user-framework.md` / `framework-annotations.md`, any `*.local.md` or `*.private.*` files, private historical versions, ledgers, personal snapshots, derived copies, and any registry/config file containing real credentials — live personal data, not distributable rules. Exclusion follows content class, not only the current filename or an `archive/` label. Blank distributable templates ship with the package. A private working package, the rule vault, and a distributable package are three distinct boundaries; archiving does not make private content public or backup-eligible.
- **Sync flow (find-then-create; never overwrite without comparing — runnable via `python scripts/vault_sync.py`)**:
  1. Find `<SkillVault>`; if it does not exist → create it and copy only an **explicit allowlist of rule files** into it (first backup). Never use an unfiltered whole-package copy: the allowlist includes `SKILL.md`, `README.md`, `LICENSE`, the active `references/` rule chapters and historical rule text, `templates/`, `scripts/`, `hooks/`, and `evals/`; it excludes all personal data and credential-bearing derivatives by class.
  2. If it exists → list files on both sides against that allowlist, then **per file**: present in source only → add to vault; present in vault only → surface to the user (means a rule file was deleted or renamed — never silently drop either side); present in both but different → diff line by line, present the difference and obtain confirmation before overwriting; identical content hash → skip. If a private historical version or credential-bearing derivative is found on either side, quarantine it from the sync and report its presence without reproducing its contents.
  3. If the precedence between differing copies is unclear, leave BOTH unchanged and report a conflict. **Timestamps are clues**, not proof of which content is authoritative; do not "keep the newest" merely because a copy, extraction, or platform sync changed its mtime.
- **Verify after syncing**: compare per-file **content hash, never file size**, across the two trees; also verify that private framework data, annotations, private historical versions, and credential-bearing derivatives are absent from vault/distribution. Report files added / updated / flagged / not synced; running a comparison is not proof that synchronization completed.
- **Trigger timing**: after every rule change to ANY file in the package (no matter how small) → must sync; on loading the skill in a new conversation → if the vault holds newer content than the current platform's copy, sync the new content back to the current platform; a read-only session with no changes → no sync needed
- **Notes**: keep the vault as this single mirror directory — no timestamped sibling copies (rotation per §14.7: the mirror itself is the one newest backup of the "rule package" function); never overwrite this vault with another skill's content. This does not conflict with the "exclude sensitive docs from distribution" rule in `10-project-archives.md` — the rule vault is a local backup, not a distributable

## 14.5 Verify after syncing [HIGH PRIORITY]

- After copying to a platform directory, compare content hashes to confirm they match; equal file sizes alone prove nothing
- Report the sync result to the user: which files changed, what was synced, and where the backup lives
- **A read-only session with no changes → no sync needed**

## 14.6 Prohibitions [MANDATORY]

- Never overwrite this rule vault with another skill's content
- Never create structurally messy extra copies outside `<SkillVault>` and its parent folder
- Never change the rules and skip the backup compare-and-sync (a stale backup means the next merge silently loses the change)
- This rule vault is a local backup and **not a distributable** — this does not conflict with the "exclude sensitive documents from distribution" rule in `10-project-archives.md`

## 14.7 Backup rotation: deduplicate by function, keep only the newest per function [MANDATORY]

Applies to **every** backup operation — rule-vault syncs, pre-test safety copies, pre-deploy snapshots, any "copy it just in case" action, regardless of whether the target is rules, code, config, or data.

### Core principle: deduplicate by FUNCTION, not by time

The old "keep 1–2 newest" rule was too crude — it assumed the newest backup covers everything older ones did. In reality, two backups with near-identical names may cover different functions; deleting the old one because a newer one exists can lose coverage of a function the new one does not provide.

### Procedure (do NOT skip)

1. **List all existing backups** related to the target (same directory, similar naming pattern)
2. **For each old backup, compare its content against the newest one** — read both, diff them. Name similarity alone is **never** sufficient grounds to delete
3. **Classify by function**, not by name or timestamp:
   - If the newest backup's content is a **functional superset** of an old one, has the same **restore semantics** and restore target, and is **verified recoverable**, it may replace the old recovery point after the confirmation required by C9; being newer or larger alone is not enough
   - If the old backup covers **some function the newest one does NOT cover**, or restores a distinct known-good state/point in time that the new one cannot replace → they are **different-function backups** → do NOT delete the old one on the grounds of "newer exists"; keep it
4. **Per function, keep only the newest backup** — when multiple same-function backups exist, prune all but the newest
5. **Final state**: each distinct function has at most 1 backup (the newest for that function)
6. **Report in the reply**: which backups were kept (path, function, why kept), which were deleted (name, size, date, why safe to delete — which old backup it was a superset of)

### Hard limits

- **Never delete a backup that is the only remaining copy of its content/function or a distinct required recovery point**. Every deletion of an existing backup is irreversible-class and requires explicit user confirmation under C9, even when a newer candidate appears equivalent; a verified superset does not silently authorize pruning.
- **If content comparison is ambiguous** (you cannot tell whether the new one covers the old one's function), treat them as different-function and keep both — do NOT guess toward deletion.
- **"They look like the same thing" is never a valid deletion reason.** "I diffed them and confirmed the new one covers every function the old one covered" is.

### Exception

The user says "keep them all this time" → follow the user.
