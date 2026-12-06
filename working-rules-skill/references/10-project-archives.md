# 10. Project Archiving and Artifact Placement

**Shared purpose**: in every new conversation the AI knows nothing about prior work; without archives it must re-investigate and re-ask — extremely inefficient.

**Companion templates**: deploy-status document fields in Appendix A of this file; changelog entry format in Appendix B; chat-log directory structure and format in Appendix C.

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
- **Recording language**: write entries in English wherever possible (token efficiency — same policy as the user framework). Keep the original Chinese where the scene is inherently Chinese (verbatim user quotes, China-specific services/terms) or where English cannot carry the meaning/nuance; short glosses where helpful. Existing Chinese entries are NOT rewritten — the policy applies to new entries only
- **Update via subagent — recommended default**: do not burn main-thread time on changelog upkeep. After a change, dispatch the update to a subagent — asynchronous, non-blocking for intermediate progress (the main AI may report the core result first); parallel dispatch is fine only with conflict-safe writes. Token cost is never a reason to skip delegation — quality is never traded for token savings. The subagent lacks the conversation context, so the dispatch prompt must carry everything: what changed and why, files touched, state before/after, verification results, key technical points, the exact target file path, the entry format (Appendix B), the language policy, and the redaction rules (§10.3/§10.4). Quality standards are NOT lowered — full Appendix-B-compliant entries, never a careless one-liner. Only non-substantive wording may vary in the handoff: **facts, timestamps, paths**, verification results, risks, unresolved items, and evidence locations must not be lost; missing context must be returned as "insufficient information", not guessed. If the subagent is unavailable or fails → the main AI writes the entry itself; never skip. Dispatch granularity is judged per scenario — the update itself is never optional. Before the Final completion reply or any later work that depends on the entry, join the write task and read back the entry; dispatched is not done.

## 10.3 Distribution exclusion and public-exposure desensitization [MANDATORY · security requirement]

Anything intended for open source or any public/shared destination must be desensitized so that sensitive content is **never exposed to others** — not only checked at the moment of pushing, but kept clean as a standing property of every public-facing tree. This section is the single publication gate; §17.5.2/§17.5.4 (secrets, commit/push discipline), §9.16 (asset inventory), and C16's privacy clause feed into it. (Expanded 2026-11-23 from the original two-document exclusion rule, which remains intact as §10.3.1.)

### 10.3.1 The two internal records must be excluded from distribution

- `DEPLOY_STATUS.md` contains server IPs, SSH info, ports, paths; `CHANGELOG_DEV.md` contains internal development records, technical details, known issues; `.task-context.md` (§10.6) holds transient session working notes. **None of these internal records may ever be distributed.** (By contrast, architectural structure, module contracts, and contributor setup needed by collaborators belong in sanitized, committed docs such as `ARCHITECTURE.md`, `CONTRIBUTING.md`, and `docs/design-references.md` per `18-collaboration-readiness.md` §18.3 — never trap shared collaborator knowledge exclusively inside git-ignored logs.)

- Do not upload either file when deploying to the server
- Exclude them via `.gitignore` or packaging config when bundling (the full `.gitignore` baseline — build outputs, dependencies, `.env`, IDE settings, plus these two files — is defined in §17.5.2; a project that lacks `.gitignore` entirely is a §17.5 gap)
- Confirm they are absent from final deliverables before going to market; the check covers working files, staging area, **Git history**, build context, editor backups, generated archives, and subagent-provided artifacts. `.gitignore` cannot remove data already committed. If historical leakage is found, stop distribution and report the required credential rotation/history-remediation decision instead of claiming the current tree is clean
- Exclude them in `.dockerignore` for Docker builds
- **When the user shares, open-sources, or sells the project, proactively remind them to check these two documents did not tag along** (enforcement hook: Pre-Output Validation check 9's distribution clause, added 2026-10-14 — before this, §10.3 had zero core-layer pointers and could not fire on packaging tasks)

### 10.3.2 Sensitive content classes — exclusion follows content, not filename

These classes must never appear in a public-facing tree, package, or publication — in any file (code, config, docs, tests, samples, comments, commit messages), regardless of filename or extension:

- **Credentials**: API keys, passwords, SSH private keys, tokens, cookies, connection strings, signed URLs, recovery codes. Values never; a reference to where a value lives is fine (§17.5.2 secrets discipline; §15.4 credential-reference handling)
- **Personal identity & profile**: real names, usernames, contact details, account identifiers, chat logs, personal framework/annotation data and its historical versions (C16 privacy), personal photos or documents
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
- **Known historical contamination = blocked/quarantined state**: a tree whose Git history already contains sensitive content cannot be made clean by the AI alone (history remediation is a user decision, §10.3.6 / C9). Such a tree is reported as BLOCKED — no publication until the user decides remediation; the standing-clean requirement applies to all NEW content immediately and to the whole tree after remediation. Pre-Output check 9 passes for such a tree by honestly reporting the blocked state, never by claiming cleanliness
- Private working copy → public tree sync is one-way and filtered by the sensitive classes above; a private value must never be copied into the public tree even temporarily

### 10.3.5 Pre-publication gate — scan, report blast radius, then confirm

Before ANY externally visible publication action (push to a public/shared remote, making a repo public, creating a release, sharing/selling a package) — **the scan, blast-radius report, and confirmation must complete BEFORE the publication command is issued, not merely before the final reply**:

1. Run the content-class scan (§10.3.2) over ALL exposure surfaces (§10.3.3), including full Git history and commit metadata — not just the files about to be pushed (run `python scripts/desensitize_scan.py --repo <target-repo>` when Python is available to automate deterministic checks alongside manual review)
2. **Report the blast radius to the user BEFORE acting**: what will become public (exposure surface), the impact scope if anything sensitive is present, and an inventory of binaries/large artifacts going out. Publication is irreversible in practice (§10.3.6)
3. Obtain the user's explicit confirmation for THIS publication (§17.5.4). A current explicit instruction to perform this exact publication satisfies this step — do not re-ask the same question; an earlier sentence or a prediction-list approval does NOT carry over (C16's clarification: prediction approval authorizes the task description, never waives the separately applicable publication-risk confirmation). If the scan or blast-radius review surfaces anything sensitive or unexpected, stop and re-confirm regardless of any prior instruction
4. Any scan hit blocks publication: remove the content first; if it already exists in history, treat it as a leak incident (§10.3.6), not a "current tree is clean" pass

### 10.3.6 Post-publication verification and leak response

- After publication, verify what actually became public through anonymous/unauthenticated access (the public view), not merely the local tree; report the verified state
- **History rewriting and force-push do not erase exposure**: old objects may remain reachable by SHA on the host, and forks, mirrors, caches, and search indexes keep copies. Never claim "removed" on the strength of a rewrite alone
- Any credential or sensitive value that was ever publicly reachable is treated as compromised: stop further distribution, report honestly, and hand the user the rotation/remediation decision (credential rotation, host-side purge request, repo deletion options with their limits). The AI never silently rewrites history or deletes a public repo to "fix" a leak — those are user decisions (C9)

## 10.4 Automatic chat-log saving [MANDATORY]

> Tier upgraded 2026-10-14 (was SITUATIONAL): the scope below has always been EVERY conversation, so the SITUATIONAL tier invited "scenario doesn't match → skip" judgments and, combined with the absence of any core-layer hook, the rule silently died from 2026-08-21 until 10-14. Enforcement now: Pre-Output Validation item 8 (SKILL.md) checks the append every turn. The current user's explicit "don't record this", no-persistence/no-log/confidentiality/read-only restriction, or an actual environment write blocker are the only skip conditions; report the applicable reason rather than silently omitting the archive.

Save each conversation with the user as plain TXT under `<ChatLogs>` (`<ChatLogs>` is defined in SKILL.md §2 — by default the user's Documents directory plus a chat-log folder named `项目对话` ("project conversations"), or its localized equivalent on other systems). Resolve `<ChatLogs>` from SKILL.md §2 to the confirmed local path before writing; the variable is shared across this chapter and its templates.

- **Directory structure**: `<ChatLogs>\<project-name>\<platform-name>\YYYY-MM-DD_对话记录.txt` (three levels: project → platform → date; keep the Chinese filename suffix `对话记录` ("chat log") as-is — it is the established on-disk convention). **Splitting subfolders by platform is critical** — the user may drive the same project with multiple AI tools simultaneously; writing to one shared file causes concurrent overwrites and lost content. Full structure example and file format in Appendix C
- **Determining the project**: user referenced a project path → use that path's project name as the folder; user is working in some directory → use that directory's name; no explicit path → judge from conversation keywords; truly undeterminable → save under `其他对话\` (the "miscellaneous conversations" folder)
- **Platform identification**: see SKILL.md section 3. Once determined, use the same platform name for the entire conversation — never switch midway
- **One file per day**: same day + same platform + same project → append to the same file, do not create a new one; different day → new file
- **What to record**: every user utterance (complete, verbatim); AI replies as shown to the user (may be condensed — keep the final reply text, plans, operational steps, conclusions; keep the key parts of very long code blocks; compress repetitive report boilerplate into bullet points); timestamps (to the minute where possible)
- **What NOT to record**: AI internal reasoning (invisible to the user); intermediate browsing/searching during tool calls; full file-read outputs (record only which file was read and the key takeaway); pure system-level logs (lint results, etc.)
- **Credential and sensitive-content redaction [MANDATORY]**: before writing, identify and redact API keys, passwords, SSH keys, cookies, bearer tokens, connection strings, signed URLs, authorization headers, recovery codes, personal/customer/commercial sensitive information, private links, internal domains, and private code or data that should not be persisted. The examples are not an exhaustive secret list. Replace secrets with `***` rather than retaining identifiable fragments; do not assume keeping a key's last four characters is safe. Mask server IPs and sensitive endpoints as `x.x.x.x` and remove secret URL parameters. Redaction is contextual: it does not automatically make long-term storage safe.

  > **Incident (actually happened)**: historical chat-log TXT files contained large amounts of real
  > platform API keys and server passwords in plaintext. Chat logs are plaintext and long-lived;
  > once synced, backed up, or shared, every credential in them leaks.
  > **Why this lives here and not in the server chapter**: the leak vector is *chat-log archiving*,
  > which happens on every project regardless of whether a server is involved.
- **When to save**: prefer saving before the final completion reply; when an early progress reply is needed, distinguish "reply delivered" from "archive persisted" and finish the archive within this conversation turn. A current user's **no-persistence**, no-log, confidentiality, or read-only instruction and the environment's actual write permissions take precedence over this archiving duty: report the skip and its reason, never work around it through a subagent or a later hidden write. Prefer the main AI writing directly via file tools or commands (e.g., PowerShell `Add-Content` append); where the platform's subagents can write files, the task may be handed off asynchronously (see `13-subagent.md`), with the main AI doing it itself on failure. **Append every turn unless the current restriction applies — do not wait until the conversation ends**
- **Durability and concurrency**: use write-then-read-back verification (or an equivalent atomic append/replace protocol) before calling the record complete. Concurrent writers to one daily log or changelog must use an append lock/atomic replacement, re-read after writing, and retry conflicts rather than silently losing entries. Before a later task relies on an asynchronously maintained changelog/deploy record, wait for or verify that the corresponding entry is durable. Restrict the log's local access and backup/synchronization scope to the intended private location; define retention/review and deletion authorization, and never equate "redacted" with "safe to distribute".
- **Scope**: all project-development conversations must be saved; rule-editing conversations go to the `技能修改` ("skill modification") project folder; casual chat and Q&A also get saved; **do not save when the user explicitly says "don't record this"**

## 10.5 Confirm placement-path stability before writing artifacts [SITUATIONAL]

When the user asks to put generated output "in the working directory" or "in some directory," **first confirm whether that directory persists long-term**, to avoid artifacts vanishing with a temporary session directory.

| Target directory nature | Handling |
|---|---|
| **Stable**: project directory, Desktop, Documents — clearly long-lived locations | Place directly |
| **Suspected temporary**: timestamped session dirs, temp dirs, the AI tool's own scratch workspace | First warn "this directory may be temporary and could be cleaned when the session ends," and ask whether to switch to a stable location |
| **Uncertain** | Ask the user: "Which exact path would you like this in?" |

After placing, tell the user the full path so they can confirm the location is right. Temporary intermediate files (e.g., debug output) do not need this confirmation.

## 10.6 Long-task working state snapshot `.task-context.md` [SITUATIONAL]

For complex multi-turn, multi-session, or context-compaction-prone tasks (High tier in `12-deep-thinking.md` §12.6), transient in-context memory degrades across `/compact` summaries or session restarts. Maintain a lightweight `.task-context.md` in the local project root (git-ignored alongside `CHANGELOG_DEV.md`, never distributed; template: `templates/task-context.template.md`):

- **Contents**: ① goal & user-confirmed constraints; ② completed milestones & verified facts; ③ ruled-out approaches / dead ends (with evidence so later turns never retry them); ④ current active step & pending blockers.
- **Lifecycle**: update at major milestone boundaries; read at session resume or after context compaction; delete or archive locally once the multi-session task concludes. Durable change history still goes into `CHANGELOG_DEV.md` (§10.2), and durable collaborator-facing architecture goes into `ARCHITECTURE.md` / `docs/` (§18.3).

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
- Pending verification (`awaiting user test` — state whether blocked by environment/permission or handed off per §7.9)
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

---

## Appendix C: Chat-Log Directory Structure and File Format

Root path: `<ChatLogs>` (defined in SKILL.md §2 — by default the user's Documents directory + a `项目对话` ("project conversations") subfolder, or its localized equivalent). Keep whatever folder name is configured on each machine.

**Directory structure (three levels: project → platform → dated file)**:

```
<ChatLogs>\
├── 电商网站项目\            (e-commerce site project)
│   ├── ZCode\
│   │   ├── 2026-06-21_对话记录.txt
│   │   └── 2026-06-22_对话记录.txt
│   └── CodeBuddy CN\
│       └── 2026-06-21_对话记录.txt
├── 技能修改\                (skill modification)
│   └── ZCode\
│       └── 2026-06-23_对话记录.txt
└── 其他对话\                (miscellaneous conversations)
    └── ZCode\
        └── 2026-07-29_对话记录.txt
```

**Why subfolders per platform**: the user may drive the same project with multiple AI development tools at once. Writing into one shared file causes concurrent overwrites and lost content. Per-platform isolation lets each write its own file without interference.

**File naming**: `YYYY-MM-DD_对话记录.txt`. Same day + same platform + same project → append to the same file; different day → new file.

**File content format**:

```
========================================
Project: XXX project
Date: 2026-06-21
========================================
[14:30] User:
Help me check why the button on this page does nothing when clicked

[14:31] AI reply:
I diagnosed this from the frontend. The button's click event was never bound,
because the JS file load order was wrong.
Fix: move the script tag to the end of body, or add the defer attribute.
File changed: index.html
```

**Redaction table (MANDATORY)** — substitute before writing to disk; never plaintext into the TXT:

| Original content | Form written to the log |
|---|---|
| API key / bearer token / cookie / recovery code | `***` (no identifiable suffix required) |
| Password | `***` |
| SSH private key content | `*** (key content redacted)` |
| Signed URL / authorization header / secret connection string | remove secret parameters/credentials; retain only a non-sensitive label |
| Personal, customer, commercial, or private code/data | `*** (sensitive content redacted)` unless persistence is explicitly authorized |
| Server public IP / sensitive internal endpoint | `x.x.x.x` |
| Port (when appearing with an IP) | `x.x.x.x:****` |
| Database connection string | keep the host type; credentials become `***` |

Reason: chat logs are plaintext and long-lived; leaked plaintext credentials are catastrophic. Historically, real platform keys and server passwords sat in plaintext at scale (see the redaction incident in §10.4 above).
