# 14. Maintenance of the Rule System Itself

This chapter governs "the act of changing the rules" itself. Rule-vault location: `<Desktop>\技能备份\SKILL.md` (`<Desktop>` per SKILL.md §2; a flat backup file on the Desktop — see 14.4 for the full sync flow).

## 14.1 Dedup check before changing [SITUATIONAL]

When the user asks to add a rule, first check for overlap with existing rules:

- **Exact duplicate** → tell the user; do not write it again
- **Partial overlap** → tell the user where it overlaps; merge
- **Check across chapters**: a new rule may overlap C1–C14 or chapters 5–13; the dedup scope is this entire skill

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

## 14.4 Back up via bidirectional compare-and-merge (v1 method) [MANDATORY]

> If you do not use git, the rule vault can be kept as a single flat backup file with bidirectional compare-and-merge (the v1 method). This trades version history for a no-tooling workflow; to stay safe, always compare before overwriting and never skip the diff.

- **Backup location (fixed)**: `<Desktop>\技能备份\SKILL.md` — a single flat backup file on the Desktop
- **Sync flow (find-then-create; never overwrite without comparing)**:
  1. Find the Desktop `技能备份` folder `<Desktop>\技能备份\`; if it does not exist → create it
  2. Find the backup file `SKILL.md`; if it does not exist → copy the current skill file there (first backup); if it exists → compare differences first, then sync
- **Compare before syncing (prevents content loss; overwriting without comparing is forbidden)**: diff the source and backup line by line — content in source but not backup → add to backup; content in backup but not source → add to source; both present but different → keep the newest version, tell the user the difference and confirm; identical → skip. Only after confirming the two files are fully identical may you sync with a copy command
- **Verify after syncing**: re-read both files to confirm content matches (compare file sizes or hashes — file fingerprints), and report the sync result to the user
- **Trigger timing**: after every rule change (no matter how small) → must sync; on loading the skill in a new conversation → if the backup is newer than the current platform's skill file, sync the new content back to the current platform; a read-only session with no changes → no sync needed
- **Notes**: keep the backup structure flat as `Desktop\技能备份\SKILL.md`; do not build other hierarchies; never overwrite this backup with another skill's content. This does not conflict with the "exclude sensitive docs from distribution" rule in `10-project-archives.md` — the rule backup is a local backup, not a distributable

## 14.5 Verify after syncing [HIGH PRIORITY]

- After copying to a platform directory, compare file sizes or hashes (file fingerprints) to confirm they match
- Report the sync result to the user: which files changed, what was synced, and where the backup lives
- **A read-only session with no changes → no sync needed**

## 14.6 Prohibitions [MANDATORY]

- Never overwrite this rule vault with another skill's content
- Never create structurally messy extra copies outside `<Desktop>\技能备份\`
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
   - If the newest backup's content is a **functional superset** of an old one (covers everything the old one covered) → the old one is redundant → **delete the old one**
   - If the old backup covers **some function the newest one does NOT cover** → they are **different-function backups** → do NOT delete the old one on the grounds of "newer exists"; keep it
4. **Per function, keep only the newest backup** — when multiple same-function backups exist, prune all but the newest
5. **Final state**: each distinct function has at most 1 backup (the newest for that function)
6. **Report in the reply**: which backups were kept (path, function, why kept), which were deleted (name, size, date, why safe to delete — which old backup it was a superset of)

### Hard limits

- **Never delete a backup that is the only remaining copy of its content/function** (no newer same-function backup exists). Such a deletion requires explicit user confirmation.
- **If content comparison is ambiguous** (you cannot tell whether the new one covers the old one's function), treat them as different-function and keep both — do NOT guess toward deletion.
- **"They look like the same thing" is never a valid deletion reason.** "I diffed them and confirmed the new one covers every function the old one covered" is.

### Exception

The user says "keep them all this time" → follow the user.
