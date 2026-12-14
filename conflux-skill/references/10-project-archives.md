# 10. Project Archiving and Artifact Placement

**Shared purpose**: in every new conversation the AI knows nothing about prior work; without archives it must re-investigate and re-ask — extremely inefficient.

**Companion templates**: deploy-status document fields in Appendix A of this file; changelog entry format in Appendix B.

## 10.1 Deploy-status document DEPLOY_STATUS.md [HIGH PRIORITY]

**Scope**: this document is required ONLY when work is actually performed ON a server (remote/SSH operations, server-side deployment or config changes) — NOT for every project that will eventually be deployed somewhere. Local development on a personal machine is fully covered by `CHANGELOG_DEV.md` (§10.2); do not create DEPLOY_STATUS.md for local-only work.

Maintain after every server-side change to a project.

- **Location**: `DEPLOY_STATUS.md` in the project root, **kept only in the local project directory** — never synced to the server. It must live in the project's actual folder, **never in the AI's own working directory**
- **Required contents** (detailed fields in Appendix A): server info, project deployment info, runtime environment and isolation method, upload-command history, current security state, change history
- **Usage**: at the start of a new conversation, read this document first to learn the recorded state — **never re-ask for already-recorded public address or deploy path without a reason**; before acting on it, revalidate live state because records may be stale or an asynchronous update may still be pending. When uploading, reuse the secret-free command template with the filename swapped and resolve authentication from its approved source; during security checks, use the recorded state as a lead and confirm current configuration; update the document immediately after any change and verify it is durable.
- **If the document does not exist**: it must be created when real server-side work on the project first happens (per the scope above); ask the user for the required information and record it
- **Recording language & update delegation**: same policy as §10.2 — English-first entries; updates delegated to a subagent by default, with a full-context dispatch prompt

## 10.2 Development changelog CHANGELOG_DEV.md [HIGH PRIORITY]

Maintain on every change to the project. **Core purpose**: when a new change breaks existing functionality, without this log the AI does not know what was changed before or which features were verified working — leading to fixes that never reach the root.

- **Location**: `CHANGELOG_DEV.md` in the project root, complementary to `DEPLOY_STATUS.md` — the latter records server deployment state; this log records every local development change. Create on the first change. **Reverse chronological order** (newest on top)
- **Entry format**: see Appendix B — change reason, files changed, state before, state after, verification results, key technical points
- **Reading the log before changing is [MANDATORY]**: on receiving any new change task, step one is reading `CHANGELOG_DEV.md`. **Pay special attention to "affected but unverified" and "known issues."** If the new change might affect a previously recorded "working feature," proactively warn the user of the risk
- **Safety checks for iterative changes**: ① read the log to learn current feature state; ② check whether the files touched by the new change are depended on by earlier features; ③ if existing features might break, warn the user explicitly; ④ after the change, verify the new feature AND remind the user to verify previously working features; ⑤ update the log immediately when done
- **Nothing skipped, nothing omitted**: record even one-line changes; **record failed changes too** — the failure reason and attempted approaches. Failure records prevent the next conversation from retrying already-failed approaches
- **Recording language**: follow the existing project language or the user’s preference. Preserve exact terminology. Never rewrite earlier entries for language consistency.
- **Update ownership**: the main agent owns the record. When delegation is permitted and useful under §13.9, it can assign the update to a subagent — asynchronous, non-blocking for intermediate progress (the main AI may report the core result first); parallel dispatch is fine only with conflict-safe writes. Token cost is never a reason to skip delegation — quality is never traded for token savings. The subagent lacks the conversation context, so the dispatch prompt must carry everything: what changed and why, files touched, state before/after, verification results, key technical points, the exact target file path, the entry format (Appendix B), the language policy, and the redaction rules (§10.3). Quality standards are NOT lowered — full Appendix-B-compliant entries, never a careless one-liner. Only non-substantive wording may vary in the handoff: **facts, timestamps, paths**, verification results, risks, unresolved items, and evidence locations must not be lost; missing context must be returned as "insufficient information", not guessed. If the subagent is unavailable or fails → the main AI writes the entry itself; never skip. Dispatch granularity is judged per scenario — the update itself is never optional. Before the Final completion reply or any later work that depends on the entry, join the write task and read back the entry; dispatched is not done.

## 10.3 Distribution exclusion and public-exposure desensitization [MANDATORY · security requirement]

Anything intended for open source or any public/shared destination must be desensitized so that sensitive content is **never exposed to others** — not only checked at the moment of pushing, but kept clean as a standing property of every public-facing tree. This section is the single publication gate; §17.5.2/§17.5.4 (secrets, commit/push discipline), §9.16 (asset inventory), and C14's privacy clause feed into it. (§10.3.1 keeps the original two-document exclusion rule.)

### 10.3.1 The two internal records must be excluded from distribution

- `DEPLOY_STATUS.md` contains server IPs, SSH info, ports, paths; `CHANGELOG_DEV.md` contains internal development records, technical details, known issues; `.task-context.md` (§10.5) holds transient session working notes. **None of these internal records may ever be distributed.** (By contrast, architectural structure, module contracts, and contributor setup needed by collaborators belong in sanitized, committed docs such as `ARCHITECTURE.md`, `CONTRIBUTING.md`, and `docs/design-references.md` per `18-collaboration-readiness.md` §18.3 — never trap shared collaborator knowledge exclusively inside git-ignored logs.)

- Do not upload either file when deploying to the server
- Exclude them via `.gitignore` or packaging config when bundling (the full `.gitignore` baseline — build outputs, dependencies, `.env`, IDE settings, plus these two files — is defined in §17.5.2; a project that lacks `.gitignore` entirely is a §17.5 gap)
- Confirm they are absent from final deliverables before going to market; the check covers working files, staging area, **Git history**, build context, editor backups, generated archives, and subagent-provided artifacts. `.gitignore` cannot remove data already committed. If historical leakage is found, stop distribution and report the required credential rotation/history-remediation decision instead of claiming the current tree is clean
- Exclude them in `.dockerignore` for Docker builds
- **When the user shares, open-sources, or sells the project, proactively remind them to check these two documents did not tag along** (enforced by the Pre-Output distribution check)

### 10.3.2 Sensitive content classes — exclusion follows content, not filename

These classes must never appear in a public-facing tree, package, or publication — in any file (code, config, docs, tests, samples, comments, commit messages), regardless of filename or extension:

- **Credentials**: API keys, passwords, SSH private keys, tokens, cookies, connection strings, signed URLs, recovery codes. Values never; a reference to where a value lives is fine (§17.5.2 secrets discipline; §15.3 credential-reference handling)
- **Personal identity & profile**: real names, usernames, contact details, account identifiers, chat logs, personal framework/annotation data and its historical versions (C14 privacy), personal photos or documents
- **Personal environment traces**: real user-home paths (`C:\Users\<username>\…`, `/home/<username>/…` with a real account name), machine names, personal directory layouts — use `<username>`-style placeholders
- **Asset inventory**: server IPs, ports, SSH configs and host aliases, private/internal domains and hostnames, account pools, service topology, deployment records. The asset list is itself an attack surface even without credentials — knowing what exists and where is half of an attack
- **Private business data**: customer/commercial data, internal pricing, non-public project internals

A filename allowlist or `.gitignore` alone is not desensitization: scan by content class. Examples in public docs use reserved documentation values (`192.0.2.x`, `2001:db8::/32`, `<lan-ip>`, `<username>`), commented out or clearly marked as placeholders — never real values "because they look harmless".

### 10.3.3 Exposure surfaces — check every place a leak can hide

- Working tree, including untracked files that packaging would sweep in; staging area; editor backups
- **Full Git history** — every commit and tag, not just HEAD; `.gitignore` cannot remove data already committed
- Commit metadata: author/committer name and email, commit messages; remote URLs with embedded tokens
- Releases and release assets; issues, PRs, comments, wiki — anything typed into the public platform is publication too
- CI logs and artifacts; build context
- Binaries and build outputs: embedded strings, source maps, debug symbols, packaged resources — a compiled artifact can carry what the source tree no longer shows
- Docs, screenshots, sample data, logs; generated archives; subagent-provided artifacts
- **The desensitization gate scripts themselves**: a check/gate script must not hardcode real sensitive values (host lists, IPs, names) — keep the real list in an untracked private file and commit only the loader, otherwise the gate becomes the leak

### 10.3.4 A public-facing tree is desensitized at ALL times, not cleaned at push time

**What counts as a public-facing tree** (operational definition): any tree with a public/shared remote configured, or explicitly designated by the user for distribution/open-sourcing (public repo working copy, distribution package, open-source mirror). A purely local/private tree is out of scope until designated; a private experiment clone of a public repo becomes public-facing the moment it is pushed back or designated for distribution.

- Any public-facing tree is kept clean from its first file. Adding sensitive content "to remove before pushing" is forbidden — the tree may be pushed, shared, screenshotted, or mirrored at any moment by anyone with access
- Desensitization is a property of the tree, verified by content scan; "we'll clean it later" and "it's only local for now" are not acceptable states for a public-facing tree
- **Known historical contamination = blocked/quarantined state**: a tree whose Git history already contains sensitive content cannot be made clean by the AI alone (history remediation is a user decision, §10.3.6 / C9). Such a tree is reported as BLOCKED — no publication until the user decides remediation; the standing-clean requirement applies to all NEW content immediately and to the whole tree after remediation. The Pre-Output distribution check passes for such a tree by honestly reporting the blocked state, never by claiming cleanliness
- Private working copy → public tree sync is one-way and filtered by the sensitive classes above; a private value must never be copied into the public tree even temporarily

### 10.3.5 Pre-publication gate — scan, report blast radius, then confirm

Before ANY externally visible publication action (push to a public/shared remote, making a repo public, creating a release, sharing/selling a package) — **the scan, blast-radius report, and confirmation must complete BEFORE the publication command is issued, not merely before the final reply**:

1. Run the content-class scan (§10.3.2) over ALL exposure surfaces (§10.3.3), including full Git history and commit metadata — not just the files about to be pushed (run `python scripts/desensitize_scan.py --repo <target-repo>` when Python is available to automate deterministic checks alongside manual review)
2. **Report the blast radius to the user BEFORE acting**: what will become public (exposure surface), the impact scope if anything sensitive is present, and an inventory of binaries/large artifacts going out. Publication is irreversible in practice (§10.3.6)
3. Obtain the user's explicit confirmation for THIS publication (§17.5.4). A current explicit instruction to perform this exact publication satisfies this step — do not re-ask the same question; an earlier sentence or a prediction-list approval does NOT carry over (C14's clarification: prediction approval authorizes the task description, never waives the separately applicable publication-risk confirmation). If the scan or blast-radius review surfaces anything sensitive or unexpected, stop and re-confirm regardless of any prior instruction
4. Any scan hit blocks publication: remove the content first; if it already exists in history, treat it as a leak incident (§10.3.6), not a "current tree is clean" pass

### 10.3.6 Post-publication verification and leak response

- After publication, verify what actually became public through anonymous/unauthenticated access (the public view), not merely the local tree; report the verified state
- **History rewriting and force-push do not erase exposure**: old objects may remain reachable by SHA on the host, and forks, mirrors, caches, and search indexes keep copies. Never claim "removed" on the strength of a rewrite alone
- Any credential or sensitive value that was ever publicly reachable is treated as compromised: stop further distribution, report honestly, and hand the user the rotation/remediation decision (credential rotation, host-side purge request, repo deletion options with their limits). The AI never silently rewrites history or deletes a public repo to "fix" a leak — those are user decisions (C9)

## 10.4 Confirm placement-path stability before writing artifacts [SITUATIONAL]

When the user asks to put generated output "in the working directory" or "in some directory," check the resolved directory for persistence and honor a specific destination, to avoid artifacts vanishing with a temporary session directory.

| Target directory nature | Handling |
|---|---|
| **Stable**: the resolved C22 home (project directory, the user's explicit path, or the one task folder under a stable workspace root) | Place directly. The Desktop, home root, and Downloads are long-lived but are NOT default homes — use them only when the user explicitly names them (§10.6) |
| **Suspected temporary**: timestamped session dirs, temp dirs, the AI tool's own scratch workspace | Honor an explicit path and mention any material retention limit. Otherwise choose a stable project or task folder per §10.6 |
| **Uncertain** | If the owner and target remain unclear, ask once before writing |

After placing, tell the user the full path so they can confirm the location is right. Temporary intermediate files (e.g., debug output) do not need this confirmation.

## 10.5 Long-task working state snapshot `.task-context.md` [SITUATIONAL]

For complex multi-turn, multi-session, or context-compaction-prone tasks (High tier in `12-deep-thinking.md` §12.6), transient in-context memory degrades across `/compact` summaries or session restarts. Maintain a lightweight `.task-context.md` in the local project root (git-ignored alongside `CHANGELOG_DEV.md`, never distributed; template: `templates/task-context.template.md`):

- **Contents**: goal IDs, confirmed scope, current constraints, superseded or revoked actions, acceptance boundary, file/build identity, observations per §1.3, ruled-out hypotheses and evidence, pending checks and next action. Reuse the existing snapshot. Read-only or no-persistence scope → maintain working context only. Avoid storing private user profiles.
- **Lifecycle**: update at milestones when permitted. On resume apply the latest instruction first. Recheck the tested file/build identity, reopen dependent checks when changed and retire canceled work. Archive locally or clean agent-owned scratch at completion within authority. Durable history belongs in `CHANGELOG_DEV.md` and sanitized architecture in shared documentation (§18.3).

## 10.6 Artifact containment — one home per task, no scattered files [MANDATORY]

Support section for core rule **C22**. The goal is neutral and universal: whatever the stack, domain, OS, or tool, **everything a piece of work produces lives in one predictable place**, so the user (or the next session) can find it, clean it, or delete it as a unit.

### 10.6.1 Resolving the home

| Situation | Home | Notes |
|---|---|---|
| User named a location for this output | Exactly that path | Use only for the named output(s). Keep all remaining files under the task folder. Apply §10.4 |
| Work belongs to an existing or new project | The project root | Use the project's own conventions (`docs/`, `scripts/`, `tests/`, `assets/`, `reports/`, `dist/`); scratch in a git-ignored `.scratch/` (or the project's existing tmp folder) |
| Work belongs to no project (one-off research, a conversion, a quick analysis) | ONE task folder under a stable workspace root the user already uses | Folder name = short task name (+ date if useful). Every file of the task goes here, including downloads and screenshots |
| Software or platform requires a fixed location (install dir, config file, system path, the agent platform's artifact directory) | That mandated location | Only for the files that genuinely must live there; report the path |
| Unclear which project the work belongs to | Ask once, in one line, proposing the most likely home | Do not write to a fallback location "for now" |

A new project folder itself is created under the established workspace root or an explicit location. A desktop-hosted project is valid. For a project already at `Desktop/Atlas/`, keep the report and package together in `Desktop/Atlas/release/` and any disposable verification files in `Desktop/Atlas/.scratch/check/`. Do not place files beside `Atlas/`.

**Continuity.** Carry the resolved base, the existing deliverables folder, scratch location and specific exceptions in task context (§10.5). Recheck them before resuming or delegating. A later instruction such as “only put the PDF on my desktop” changes the PDF destination alone. “Put everything for this task in folder B” changes the task destination. Reconcile only files known to belong to this task, preserve earlier versions where needed, and avoid replacing unrelated files. A new unrelated task resolves its own base and starts without inherited exceptions.

**Common cases**
- With no project, use a single named workspace folder, e.g. `Quarterly review/`. Keep final files together and temporary conversions under its scratch subfolder. Reuse that folder for follow-ups.
- A tool working in a different directory needs an explicit output path. Direct downloads, extracted files, screenshots, logs and test reports to the chosen locations before execution. Configure task-specific output and temporary directories per process where supported. Do not modify global preferences just to route one task.
- An existing project may require specific files in its root. Keep those in their expected locations. Reuse an existing output directory instead of creating several alternatives for the same purpose.

### 10.6.2 What counts (everything)

Source code, docs, reports, plans, notes, screenshots, recordings, logs, test fixtures, sample data, scratch/probe scripts, downloaded installers or datasets, exported files, extracted archives, generated archives, backups, build/test output, and files written by tools or subagents on the AI's behalf. If the AI caused the file to exist, C22 governs where it lives.

### 10.6.3 Tool and command defaults

Many tools write to a default folder unless told otherwise: browser downloads, screenshot/recording tools, test-runner reports, archivers, package caches, exporters, "save as" dialogs, `curl -O`/`wget` (current directory), and any command run from an unrelated working directory. Before running them, **set the output path or working directory explicitly to the home**. Only relocate a file when its creation by this task is proven, the destination is clear and the operation is permitted. Record it in the manifest.

**Optional preflight.** Pass the confirmed absolute project/task folder via `--home` or `ARTIFACT_HOME`, or restore `artifact_home` from an explicitly configured task file. Use `--strict` and repeat `--path` to check all known targets before a batch. A single out-of-scope path blocks the batch. Use `--allow-file` for a specific user-named file on that operation only. A command's current working directory resolves relative paths and never grants a new output scope. Unknown tool effects still need explicit routing and a check of actual results. See `hooks/README.md`.

### 10.6.4 Copies, versions, and backups

- Work in place; version control is the history. Do not create sibling copies of a project or file (`-fixed`, `-new`, `-v2`, `-final`, `-audit-<date>`, `-backup`, `.zip`).
- A genuinely needed pre-change safety copy goes into the project's single backup location or the configured vault, follows §14.7's one-per-function rotation, and is reported.
- Deliverable packages (zip, installer, build) go inside the project (`dist/`, `release/`) unless the user names another place.

### 10.6.5 Scratch lifecycle and the end-of-task stray sweep

1. Scratch lives inside the home (`.scratch/` or equivalent, git-ignored).
2. On success, interruption or failure, account for scratch created by this task. Remove only verified, disposable task-owned items when authorized. Keep recovery material and list anything retained with the reason.
3. **Stray sweep**: use a task-scoped write log or before/after inventory. Where explicitly permitted, `python scripts/check_artifact_location.py --sweep --since-minutes <N>` lists recent candidates. Time alone never proves authorship. Avoid inspecting unrelated directories. Check a planned path with `--path <file> --home <dir>`. Mark unobserved writes or unconfigured checks as such.
4. Report the **file manifest** under §1.2 with the working folder, created/moved/deleted paths, approved exceptions, scratch retained and unresolved writes. Do not declare a clean result from an incomplete inventory.

### 10.6.6 Existing clutter and boundaries

- Files the AI did not create belong to the user: never move, rename, or delete them without confirmation (C9). When the user asks to tidy up, first inventory and propose a grouping plan (what goes where, what looks deletable and why), then act only on approval.
- Containment never overrides privacy or distribution rules: private records (`CHANGELOG_DEV.md`, `DEPLOY_STATUS.md`, `.task-context.md`) stay in the project but excluded from distribution (§10.3); public-facing trees stay desensitized.
- Subagents receive the exact home in their dispatch prompt (§13.2) and must not choose their own output location.

### 10.6.7 Forbidden list

- Writing outputs to the Desktop root, home root, Downloads, temp, or a drive root without an explicit user instruction or a mandated-location reason
- Letting a tool drop files into its default folder, or running file-producing commands from an unrelated working directory
- Creating sibling copies or archives of a project next to it instead of working in place
- Spreading one task's files across several unrelated folders
- Leaving AI-created scratch behind without listing it; omitting the file manifest after writing files
- Moving or deleting the user's existing files to "tidy up" without confirmation

---

## Appendix A: Deploy-Status Document Template

Lives in the **project root**, local only, never uploaded to the server, always excluded from distribution.

```markdown
# Deployment Status

> This file contains sensitive server information. Never upload to the server; never distribute with the project.
> Already excluded via .gitignore / .dockerignore.

## Server Info
- Public IP / domain:
- SSH connection: port / username / key path (**never the password itself**)
- Server OS and version: e.g., Ubuntu 22.04
- Other projects already deployed on this server: (list them to avoid conflicts)

## Project Deployment Info
- Deploy path: e.g., /var/www/myproject
- Web server: Nginx / Apache + config file path
- Project port:
- Process manager: pm2 / systemd / supervisor + service name
- Database: type, version, location (**no passwords**)

## Runtime Environment and Isolation
- Deployment type: bare / Docker container / virtualenv venv / conda
- Docker (if used): version, container name, image name, docker-compose path, volume mounts, port mappings, restart policy
- Virtualenv (if used): path, Python / Node version
- Bare deployment (if used): runtime version, global dependencies
- Dependency management: pip vs pipenv/poetry; npm vs yarn/pnpm; dependency file paths

## Upload Command History
Record a **parameterized, secret-free command template** with the confirmed non-secret destination, local path, and server path,
so future uploads of similar files can reuse it without re-asking the user. Do not persist passwords,
key passphrases, bearer tokens, signed URL credentials, or other secret command arguments; store only
the approved credential-source reference. A private deployment record remains local-only and excluded
from distribution even when its commands contain no secrets.

    scp -r <Desktop>\<project>\dist/* root@203.0.113.10:/var/www/myproject/dist/
    (203.0.113.10 is an RFC 5737 documentation IP — replace with the confirmed non-secret destination;
    resolve authentication from the approved secret source, never record it here)

## Current Security State
- SSL certificate: installed? / domain / expiry / auto-renewal?
- Firewall: enabled? / which ports allowed
- SSH security: password login disabled? / root login disabled?
- Fail2ban: installed? running?
- Other security config:

## Change History
### [date]
- What changed: files / config / dependencies
- Why:
- Files uploaded and the command used:
- Post-change verification result:
```

---

## Appendix B: Changelog Template

Lives in the **project root**, reverse chronological (newest on top), always excluded from distribution.

```markdown
## [date] Change title (one-sentence summary)

### Reason
Why this change was made (user request / bug fix / UX improvement)

### Files changed
- `file path`: what changed (down to function / module / config item)

### State before
- How this feature/module worked before (brief)
- Which features were verified working (list the currently working feature inventory)

### State after
- How it works now
- Which features are affected (possibly impacted but unverified)

### Verification results
- Verified working after the change: list each item with its C3/§6.7 verification method (`passed — automated test`, `passed — real-browser/manual by AI`, or `passed — user-confirmed`)
- Pending verification (`blocked` or `not_run` — state whether blocked by environment/permission or handed off per §7.9)
- Any known issues or failed checks (new problems or unrun legacy gaps)

### Key technical points
- Key technical problems hit during the change and their solutions
  (e.g., Electron 38 sandbox makes require unavailable)
- Dependency versions / environment info (e.g., Electron 38.8.6, Python 3.11)
```

**Fields that must never be omitted**:

| Field | Consequence of omitting |
|---|---|
| **State before + working-feature inventory** | Next change does not know what used to work; breakage goes unnoticed |
| **Affected but unverified** | This is where the next bug most likely appears; without it, everything gets re-diagnosed |
| **Known issues** | The next conversation re-investigates old problems as if they were new bugs |
| **Key technical points** | The same trap gets stepped on repeatedly, re-researched every time |

**Usage essentials**: reading this file before changing is mandatory; record even tiny changes; record failed changes too (failure reason and attempted approaches); when a new change might affect a recorded "working feature," proactively warn the user.
