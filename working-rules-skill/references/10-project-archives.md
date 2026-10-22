# 10. Project Archiving and Artifact Placement

**Shared purpose**: in every new conversation the AI knows nothing about prior work; without archives it must re-investigate and re-ask — extremely inefficient.

**Companion templates**: deploy-status document fields in Appendix A of this file; changelog entry format in Appendix B; chat-log directory structure and format in Appendix C.

## 10.1 Deploy-status document DEPLOY_STATUS.md [HIGH PRIORITY]

**Scope**: this document is required ONLY when work is actually performed ON a server (remote/SSH operations, server-side deployment or config changes) — NOT for every project that will eventually be deployed somewhere. Local development on a personal machine is fully covered by `CHANGELOG_DEV.md` (§10.2); do not create DEPLOY_STATUS.md for local-only work.

Maintain after every server-side change to a project.

- **Location**: `DEPLOY_STATUS.md` in the project root, **kept only in the local project directory** — never synced to the server. It must live in the project's actual folder, **never in the AI's own working directory**
- **Required contents** (detailed fields in Appendix A): server info, project deployment info, runtime environment and isolation method, upload-command history, current security state, change history
- **Usage**: at the start of a new conversation, read this document first to learn the current state — **never re-ask for the public address or deploy path**; when uploading, reuse the recorded command with the filename swapped; during security checks, read the recorded security state directly; update the document immediately after any change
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
- **Update via subagent — recommended default**: do not burn main-thread time on changelog upkeep. After a change, dispatch the update to a subagent — asynchronous, non-blocking (the main AI replies to the user immediately); parallel dispatch is fine; token cost is never a reason to skip delegation — quality is never traded for token savings. The subagent lacks the conversation context, so the dispatch prompt must carry everything: what changed and why, files touched, state before/after, verification results, key technical points, the exact target file path, the entry format (Appendix B), the language policy, and the redaction rules (§10.3/§10.4). Quality standards are NOT lowered — full Appendix-B-compliant entries, never a careless one-liner. Small information loss in the handoff is acceptable; pre-empt known gaps in the dispatch prompt up front. If the subagent is unavailable or fails → the main AI writes the entry itself; never skip. Dispatch granularity is judged per scenario — the update itself is never optional

## 10.3 These two documents must be excluded from distribution [MANDATORY · security requirement]

`DEPLOY_STATUS.md` contains server IPs, SSH info, ports, paths; `CHANGELOG_DEV.md` contains internal development records, technical details, known issues. **Neither may ever be distributed.**

- Do not upload either file when deploying to the server
- Exclude them via `.gitignore` or packaging config when bundling (the full `.gitignore` baseline — build outputs, dependencies, `.env`, IDE settings, plus these two files — is defined in §17.5.2; a project that lacks `.gitignore` entirely is a §17.5 gap)
- Confirm they are absent from final deliverables before going to market
- Exclude them in `.dockerignore` for Docker builds
- **When the user shares, open-sources, or sells the project, proactively remind them to check these two documents did not tag along** (enforcement hook: Pre-Output Validation check 9's distribution clause, added 2026-10-14 — before this, §10.3 had zero core-layer pointers and could not fire on packaging tasks)

## 10.4 Automatic chat-log saving [MANDATORY]

> Tier upgraded 2026-10-14 (was SITUATIONAL): the scope below has always been EVERY conversation, so the SITUATIONAL tier invited "scenario doesn't match → skip" judgments and, combined with the absence of any core-layer hook, the rule silently died from 2026-08-21 until 10-14. Enforcement now: Pre-Output Validation item 8 (SKILL.md) checks the append every turn. The only skip condition remains the user's explicit "don't record this".

Save each conversation with the user as plain TXT under `<ChatLogs>` (`<ChatLogs>` is defined in SKILL.md §2 — by default the user's Documents directory plus a chat-log folder named `项目对话` ("project conversations"), or its localized equivalent on other systems). The path is written directly — not hidden behind abstraction — so it stays visible and easy to edit per machine.

- **Directory structure**: `<ChatLogs>\<project-name>\<platform-name>\YYYY-MM-DD_对话记录.txt` (three levels: project → platform → date; keep the Chinese filename suffix `对话记录` ("chat log") as-is — it is the established on-disk convention). **Splitting subfolders by platform is critical** — the user may drive the same project with multiple AI tools simultaneously; writing to one shared file causes concurrent overwrites and lost content. Full structure example and file format in Appendix C
- **Determining the project**: user referenced a project path → use that path's project name as the folder; user is working in some directory → use that directory's name; no explicit path → judge from conversation keywords; truly undeterminable → save under `其他对话\` (the "miscellaneous conversations" folder)
- **Platform identification**: see SKILL.md section 3. Once determined, use the same platform name for the entire conversation — never switch midway
- **One file per day**: same day + same platform + same project → append to the same file, do not create a new one; different day → new file
- **What to record**: every user utterance (complete, verbatim); AI replies as shown to the user (may be condensed — keep the final reply text, plans, operational steps, conclusions; keep the key parts of very long code blocks; compress repetitive report boilerplate into bullet points); timestamps (to the minute where possible)
- **What NOT to record**: AI internal reasoning (invisible to the user); intermediate browsing/searching during tool calls; full file-read outputs (record only which file was read and the key takeaway); pure system-level logs (lint results, etc.)
- **Credential redaction [MANDATORY]**: any API key, password, SSH key, server public IP+port, or database password **must be redacted before writing to disk** (keep last 4 characters only, replace with `***`, write IPs as `x.x.x.x`) — never plaintext into the TXT.

  > **Incident (actually happened)**: historical chat-log TXT files contained large amounts of real
  > platform API keys and server passwords in plaintext. Chat logs are plaintext and long-lived;
  > once synced, backed up, or shared, every credential in them leaks.
  > **Why this lives here and not in the server chapter**: the leak vector is *chat-log archiving*,
  > which happens on every project regardless of whether a server is involved.
- **When to save**: reply to the user first, then save the log. Saving just needs to happen within this conversation turn — not literally "simultaneously" with the reply. Prefer the main AI writing directly via file tools or commands (e.g., PowerShell `Add-Content` append); where the platform's subagents can write files, the task may be handed off asynchronously (see `13-subagent.md`), with the main AI doing it itself on failure. **Append every turn — do not wait until the conversation ends**
- **Scope**: all project-development conversations must be saved; rule-editing conversations go to the `技能修改` ("skill modification") project folder; casual chat and Q&A also get saved; **do not save when the user explicitly says "don't record this"**

## 10.5 Confirm placement-path stability before writing artifacts [SITUATIONAL]

When the user asks to put generated output "in the working directory" or "in some directory," **first confirm whether that directory persists long-term**, to avoid artifacts vanishing with a temporary session directory.

| Target directory nature | Handling |
|---|---|
| **Stable**: project directory, Desktop, Documents — clearly long-lived locations | Place directly |
| **Suspected temporary**: timestamped session dirs, temp dirs, the AI tool's own scratch workspace | First warn "this directory may be temporary and could be cleaned when the session ends," and ask whether to switch to a stable location |
| **Uncertain** | Ask the user: "Which exact path would you like this in?" |

After placing, tell the user the full path so they can confirm the location is right. Temporary intermediate files (e.g., debug output) do not need this confirmation.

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
Record the actual full commands used (with real public address, local path, server path),
so future uploads of similar files just reuse them without re-asking the user.

    scp -r <Desktop>\<project>\dist/* root@203.0.113.10:/var/www/myproject/dist/
    (203.0.113.10 is an RFC 5737 documentation IP — replace with the real server address)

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
- Which features were verified working after the change (user-confirmed)
- Which features were not verified (user has not tested)
- Any known issues (new problems introduced by this change)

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
| API key | last 4 chars only, e.g., `sk-***a1b2` |
| Password | `***` |
| SSH private key content | `*** (key content redacted)` |
| Server public IP | `x.x.x.x` |
| Port (when appearing with an IP) | `x.x.x.x:****` |
| Database connection string | keep the host type; credentials become `***` |

Reason: chat logs are plaintext and long-lived; leaked plaintext credentials are catastrophic. Historically, real platform keys and server passwords sat in plaintext at scale (see the matching redaction incident in `09-server-deploy.md` Appendix E).
