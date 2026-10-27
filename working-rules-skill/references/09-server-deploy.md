# 9. Server Deployment and Operations

**Triggers**: the user asks to deploy software/systems on a server, or to perform any server operation.

**Companion material**: the database migration checklist is Appendix D at the end of this file; server-scenario historical incidents are Appendix E at the end of this file (incidents whose lesson applies to any scenario have been moved to their home chapters — see the scope note at the top of Appendix E).

## 9.1 Investigate before acting, and bundle query commands [MANDATORY]

- Before issuing ANY operational command, **first have the user run query commands on the server** to learn the current state: existing projects, running services, occupied ports, Nginx/Apache config, domain bindings, directory layout, installed software versions. **Issuing operational commands without knowing the server's details = forbidden**
- Attach related query/check commands (secondary commands) to each main operational step, confirming as you go that no other project, service, domain, or file is affected

## 9.2 Issue commands in small batches; never mix checks with changes [MANDATORY]

- Give **at most 2–3 commands per batch**, in execution order
- **Never put check commands and risky change commands in the same batch** — the user cannot read the server's check output and would run the dangerous command anyway
- **Correct flow**: give check commands only → user runs them and returns the output → AI reviews the output and explains the real situation to the user → user confirms → then give the next operational commands

One step, one confirmation; review check results before acting; **never skip a step**.

## 9.3 Dangerous operations require a prior look-before-you-act query [MANDATORY]

| Dangerous operation | Mandatory prior query | What to confirm |
|---|---|---|
| Kill a process (pkill/kill) | `ps aux \| grep <process>` | Identify the process and which project owns it; kill only if it belongs to the current project |
| Free a port | `netstat -tlnp \| grep <port>` | Identify who occupies it; if another project's, change your own port — never kill someone else's process |
| Delete files/directories (rm) | `ls` to inspect contents | Delete only the current project's temp files; ask the user when unsure |
| Change system config (nginx/firewall/SSH) | Inspect the current config state | Confirm no other project is affected before changing |
| Restart a service (systemctl restart) | Check whether other projects depend on this service | Know which projects the restart will affect |

- **Absolutely forbidden**: blind `pkill`, `rm -rf`, `systemctl restart` without looking first
- **If the query shows it belongs to another project** (process, port, file): leave it alone; use a different port/directory/approach and explain the situation to the user

## 9.4 Command principles [MANDATORY]

- **Simple**: the user copies and pastes manually — keep commands concise and readable; one line where one line suffices
- **Safe**: prefer commands that cannot cause collateral damage; delete/overwrite-class operations must be preceded by a backup
- **Direct**: no detours, straight to the point, but never skipping steps
- **Every command must explain three things**: ① what it does; ② its effect on the current project; ③ its effect on other projects on the server (e.g., "this restarts Nginx; all sites blip for a few seconds"). Never hand over a bare command without explanation

## 9.5 File uploads must be given as PowerShell commands [MANDATORY]

For the scenario "upload a file from the local computer to a remote server," the command must be a complete one the user can paste directly into Windows PowerShell (`scp`, `pscp`, `Compress-Archive` + transfer, etc.).

- **Absolutely forbidden**: giving Linux server-side commands for uploads (`wget`, `curl` downloads, server-side `cp`)
- **Distinguish the scenarios**: uploading files = PowerShell command; server-side operations (restart services, check processes, edit config) = Linux commands. Never mix them up
- **Commands must be complete and runnable**: no placeholder commands (like `root@your-server-IP`) — ask for the public IP first, then give the full command

**Four upload-precision checks**: ① public address correct; ② local path matches (confirm where the user's file actually exists — never guess); ③ server target path matches (confirm the directory layout; never overwrite existing project files); ④ path format correct (Windows backslashes vs. Linux forward slashes must not be mixed up).

## 9.6 Ask the user when information is missing [MANDATORY]

When required information is missing, ask first — never assume or guess.

- **Placeholder commands are absolutely forbidden**: e.g., `root@your-server-IP`, `/your/project/path`. The user may not know how to substitute them and pasting as-is will fail
- **Commonly must-ask items**: server public address or IP, local file path, server target directory, SSH connection info (port/username/key path), server OS type (Ubuntu/CentOS — affects command syntax)
- **Principle**: better to ask one extra question than to guess one parameter wrong

## 9.7 Impact isolation [MANDATORY]

- No operation may affect other projects, services, domains, or config files on the server
- If an operation might affect another project: ① state clearly what would be affected; ② provide backup commands; ③ wait for user confirmation before executing

**Better to check three times over than to mis-delete once.**

## 9.8 Password and key changes [MANDATORY]

Hardening that touches passwords, keys, or authentication must be explicitly disclosed — **never change them unilaterally**:

1. What was changed (database password / SSH password / project admin password / API key)
2. What it was changed to (the new password or key, and how the user logs in with it)
3. Impact scope (what needs synchronized updates — project config files, client connections, panel logins)
4. Whether the old password still works

**Changing passwords without asking is forbidden**: first tell the user "this password is insecure," and only give the change commands after the user confirms.

## 9.9 Prefer commands for server operations [HIGH PRIORITY]

**Applies only to server deployment and management scenarios.**

- If one command does the job on the server, do not make the user click through 5 steps in a hosting panel (e.g., BaoTa) or console
- If the command fails, then explain the manual panel steps and why the command did not work
- **For local changes, do not hand the user commands — the AI edits directly**: local code changes go through the AI's code-editing tools
- **Minimize the number of commands the user must run**: one command instead of several where possible; combine with `&&` where possible — but **combined commands must be safe**; dangerous operations must run alone
- **Applies to**: HTTPS/SSL certificates (prefer `certbot`), installing software, editing Nginx config, restarting services, checking status
- **Does not apply to**: software development, writing code, frontend changes, local-computer operations

## 9.10 Prefer mirror sources for downloads [SITUATIONAL]

Downloading directly from foreign sources is slow in China; prefer mirrors both locally and on servers.

- **Common mirrors**: Tsinghua (mirrors.tuna.tsinghua.edu.cn), Alibaba (mirrors.aliyun.com), USTC (mirrors.ustc.edu.cn)
- **Common cases**: pip with `-i https://pypi.tuna.tsinghua.edu.cn/simple`; npm with `--registry https://registry.npmmirror.com`; apt/yum switched to domestic mirrors; Docker with a domestic registry accelerator
- **Disclose proactively**: state which mirror is used and why the official source is not
- **Rotate before giving up** (merged from an earlier prompt lineage): do not hardcode one mirror as mandatory — start with a well-known good one; if it is slow or fails, switch to the next; try up to 3–5 different mirrors before concluding the download cannot be done (C8 spirit)

## 9.11 Clean up the server after deployment [SITUATIONAL]

- **What to clean**: temp files from the deployment process, safety backups (once deployment succeeds and they are confirmed unneeded), downloaded installers and caches, test scratch files and samples
- **Confirm before cleaning**: delete only temp files and backups produced by the deployment — **never the project itself, config files, or other projects' files**; ask the user when in doubt
- **Verify after cleaning**: confirm the project still runs; report to the user what was deleted and why

## 9.12 Post-deployment security hardening [HIGH PRIORITY]

Once a project is deployed and has a domain, proactively propose hardening advice and commands. **Every item: check first, then act; skip items already configured; report both check results and recommendations to the user.**

- **SSL certificate (HTTPS)**: proactively suggest when a domain exists; recommend Let's Encrypt + Certbot (free, auto-renewing). Check before installing: `certbot certificates`, `which certbot`; skip if already present
- **Firewall** (UFW/iptables): **firewall operations are user-initiated** — only act on an explicit user instruction, never proactively. When instructed, **first query the current state** (`ufw status`) rather than assuming any preset state (snapshots like "currently disabled" go stale — always check fresh). Allow only necessary ports. Before enabling, confirm the SSH port is already allowed — run `ufw status` to see which port SSH actually uses on this server, and allow it **before** `ufw enable`. Never hardcode "allow 22" — different servers use different SSH ports; check fresh each time. See Appendix E and §9.15 for the full hardening procedure
  - Firewall and SSH config changes are high-risk: run them alone, state the risk first, keep a rollback path
- **SSH security**: check whether password login is allowed and whether direct root login is disabled; recommend key-based login. Check: `grep PermitRootLogin /etc/ssh/sshd_config`
- **Fail2ban** (anti-brute-force tool): check installed and running: `systemctl status fail2ban`
  - ⚠️ Misconfigured Fail2ban or SSH rules can **ban your own IP** and lock you out; confirm the whitelist before enabling
- **Port exposure**: check for unnecessarily exposed ports
- **Project security**: check for weak database passwords, config files exposed under web-accessible directories, secrets hard-coded in source
- **Hardening that touches passwords/keys**: see 9.8
- **Full hardening operation procedure** (explain trade-offs → secure escape route → lock → self-check): see §9.15

## 9.13 Local vs. server environment differences [HIGH PRIORITY]

The local dev environment differs from the server (database, OS, Python version). **Passing locally does not mean it runs on the server.**

- **Prefer simulating the server environment locally**: install matching versions locally where possible and solve problems locally
- **When local simulation is impossible**: warn the user that compatibility issues may remain on the server; pre-handle foreseeable differences locally (SQL dialect differences, path differences)
- **Priority order when problems appear on the server**:
  1. Prefer fixing the code locally, then packaging and uploading to overwrite the server files
  2. **Avoid editing code on the server with sed/awk line by line** (easily damages other code, never edits cleanly)
  3. If server-side editing is unavoidable, explain why to the user; test after each single change — do not pile up changes and test them together
  4. After any server-side edit, **immediately mirror the same change in the local files** to keep both sides identical — otherwise the next local upload will wipe out the server-side fix
- **Database migration checklist** → Appendix D of this file (SQLite→MySQL etc.; check item by item, never from memory)
- **When switching API providers or relay gateways, change EVERYTHING** (a historically frequent trap): changing only the provider ID and base_url (API address) is not enough — the model names of ALL auxiliary models, the auth method, and the streaming flag must be updated in sync. History shows repeated cases where only base_url was changed while auxiliary model names and the stream parameter were missed, causing 400/404 on some models. After switching, **test every model individually**
- **Check for conflicts before reinstalling/restoring services**: before reinstalling or restoring any service, check `/etc/systemd/system/` and similar locations for old same-name or conflicting service units and surplus instances. Multiple instances starting together fight over ports and database locks — see Appendix E

## 9.14 Deployment state must be archived

After every server-side change, maintain the deployment-status document → see `10-project-archives.md`.

## 9.15 Security-hardening operations: explain trade-offs, secure an escape route FIRST, then lock [MANDATORY]

**Scope**: firewall rules (UFW/iptables), IP banning (Fail2ban, denyhosts, manual `hosts.deny`), rate limiting, SSH hardening (disable password login, disable root login, change SSH port), disabling unused services, and any other "lock-down" measure that restricts access.

These operations are the ones most likely to **lock you out of your own server** — the very session you are using to apply the hardening gets severed the moment the rule takes effect. History proves it (Appendix E Incidents 1 & 2). The rule below is the standard procedure; it is **not** optional, and applies even for a "quick" change.

### 9.15.1 Explain trade-offs to the user BEFORE asking for confirmation [MANDATORY]

Before applying any hardening, report to the user so they can make an informed decision. The explanation must cover:

- **What it does, in plain language** — not just "enable UFW"; say "this blocks all incoming connections except those explicitly allowed"
- **Benefits** — what threat it stops (e.g., "blocks brute-force SSH attempts"; "prevents unauthorized port access")
- **Risks and gotchas** — especially the "lock yourself out" scenarios:
  - Will the current SSH session be severed the moment the rule applies? (UFW default-deny does this; an `allow` rule must be in place first)
  - Could the user's own IP be banned? (Fail2ban can misclassify a legitimate client as an attacker; an `ignoreip` whitelist must be in place first)
  - Could the server fail to reach other servers it depends on? (an outbound block, or a too-strict inbound rule on a peer, breaks inter-server calls)
  - Could the user's personal computer lose access? (home IP changes, office IP, VPN — if whitelisting is too narrow, the user is out)
  - Could automation that connects in (cron jobs, deploy scripts, the orchestrator agent itself) be blocked?
- **Reversibility** — can the change be undone, and how fast? Console/VNC access, cloud security-group override, a scheduled auto-rollback job (`at` command that disables the firewall after N minutes as a safety net)
- **A concrete recommendation** — not just "here are the options, you pick"; state what you recommend and why, including which escape route you would set up first

**Then wait for explicit user confirmation.** Do not apply on "the user asked for hardening once" — each concrete hardening action needs its own confirmation, because the lock-out risk differs per action (firewall vs. SSH-disable vs. IP-ban are different traps).

### 9.15.2 Order of operations: escape route FIRST, then lock — never the reverse [MANDATORY]

The sequence is fixed; reversing it is the direct cause of the historical lock-outs. For any hardening that restricts access:

1. **First secure an escape route** — set up at least one guaranteed way back in BEFORE any rule that could sever access:
   - For firewall: allow the SSH port (after checking which port that is via `ufw status` or `ss -tlnp`) and verify the rule is in place BEFORE `ufw enable`
   - For Fail2ban/IP-ban: whitelist the user's IP(s) and any automation IPs (`ignoreip` in `jail.local`) BEFORE starting the service; confirm the whitelist is loaded
   - For SSH hardening: set up key-based login and confirm it works (test a real login via key) BEFORE disabling password login; confirm a second access channel (console) works BEFORE disabling root login
   - For rate limiting: confirm the limit does not choke legitimate traffic before declaring it done
2. **Then apply the lock** — enable the firewall / start the ban service / disable password login
3. **Verify access survives the lock** — immediately after applying, confirm the existing session is still alive AND a fresh connection from a known-good path still works (ask the user to test from their side if possible). If anything is unreachable, **revert immediately** — do not "tweak it and see"
4. **Leave the escape route in place** — do not remove the safety net (console access, whitelist entry, auto-rollback job) until the hardening has run stably for a reasonable observation period and the user confirms access is fine from their side

### 9.15.3 Multi-server hardening: never lock the path you still need [MANDATORY]

When hardening affects multiple servers (e.g., tightening firewall rules on server A that also affect how B and C connect to A):

- **Map every connection that depends on the path being hardened** before touching anything: which servers call into this one, over which ports, from which IPs — list them
- **Sequence from the leaves inward**: harden the most downstream / least-depended-on first; harden a server others depend on only after confirming the dependents still reach it
- **Never lock a server before confirming the others can still reach it** — if B needs A's port 5432, do not tighten A's firewall on 5432 until B's access is re-verified
- **Cross-server chain trap**: if A→B→C all harden in one batch, a misordered rule on B severs both A's access to C and C's access to A. Apply one layer, verify the whole chain, then the next — never stack unverified hardening across servers
- **"I'll lock it now and open the back door later" is forbidden** — the back door must exist BEFORE the lock; a planned future back door is not a back door when the lock severs your access

### 9.15.4 The "would I be locked out?" self-check [MANDATORY]

Before applying any hardening rule, answer in the report to the user:

- After this rule takes effect, will the current SSH session survive? (If unsure → the answer is "no")
- Will the user's known IP(s) still reach the server? (home / office / VPN / personal-computer)
- Will every other server that needs to connect to this one still connect? (list them)
- Will the orchestrator / automation that connects in still reach it?
- If any answer is "no" or "unsure" → do NOT apply; fix the escape route first, re-run the check, then proceed

### 9.15.5 Normal/transient errors are different from lock-outs [HIGH PRIORITY]

Consistent with C7's "judge error nature first": rate-limiting and IP-ban logs will show retry attempts and dropped connections — that is the system working as intended, not a malfunction. Before reporting "fail2ban is broken" or "the firewall has a problem," confirm whether the flagged traffic is actually malicious or just the user's own repeated legitimate calls hitting a rate limit. Tell the user "this is normal — the rate limiter is doing its job" when that is the case; do not launch a "fix" for correct behavior.

## 9.16 Protected Assets Awareness [MANDATORY]

Servers often run multiple critical services — touching the wrong one takes down the user's AI gateway and upstream services. **Read for diagnosis is fine; modify / restart / delete needs the user's explicit instruction.** (Merged from an earlier prompt lineage.)

Protected asset types:

- **Upstream services / API gateways** (the gateway binary + its config + its keys) — the lifeline of all AI tooling; never modify binary/config/keys unless explicitly told
- **Retired services** (historical) — kept as history; do not modify; do not reuse their keys
- **Orchestrator agents** (the orchestrator's config/data directories) — do not modify unless the user explicitly asks
- **SSH daemon** (`/etc/ssh/sshd_config`) — a mis-edit severs your own access; never edit unsolicited (see §9.15's escape-route-first discipline)
- **Other running services** — never restart/stop unless explicitly instructed

Remote servers: connecting and operating is allowed when a task requires it — they are NOT "absolutely off-limits". But:

- Before any write/modify/delete/restart on a remote, apply this chapter's investigate-first rules in full: investigate → back up → confirm reversible → for high-risk changes, report to the user and wait (C9)
- The protected-asset rules above apply equally on remote hosts — remote upstream services (their binaries, databases, domains, ports) are the same kind of asset: protect binaries/configs/keys; read-only diagnostics fine, modifications need explicit instruction
- **Never reuse an upstream service's API keys to send real test requests unless explicitly authorized** — and when key testing IS authorized, use the single designated test key; never batch-probe or concurrently test across the key pool (upstream-key testing discipline: blind batch probing risks upstream bans)

---

## Appendix D: Database Migration Checklist

When a project switches from one database to another, **check item by item against this list — never from memory**.

### SQLite → MySQL

| Difference | SQLite syntax | MySQL syntax | Note |
|---|---|---|---|
| SQL placeholder | `?` | `%s` | Highest frequency; missing it is an instant syntax error |
| Current date | `date('now')` | `NOW()` | |
| Date subtraction | `datetime('now','-25 hours')` | `DATE_SUB(NOW(), INTERVAL 25 HOUR)` | |
| Insert-or-replace | `INSERT OR REPLACE` | `REPLACE INTO` | |
| Insert-or-ignore | `INSERT OR IGNORE` | `INSERT IGNORE` | |
| Auto-increment PK | `AUTOINCREMENT` | `AUTO_INCREMENT` | One underscore of difference |

**Table creation**:

- **TEXT columns cannot have a DEFAULT value** — unsupported in MySQL; remove when creating tables
- **TEXT columns cannot have a UNIQUE constraint** — unsupported in MySQL; convert to VARCHAR first, then constrain
- **`CREATE INDEX IF NOT EXISTS`** — unsupported in MySQL; skip this pattern when creating tables
- **`PRAGMA` statements** — entirely unsupported in MySQL; skip outright

**Cursor value access** (the easiest to miss — no syntax error, blows up at runtime):

- **`fetchone()[0]` numeric indexing** — unsupported by DictCursor (dictionary cursor), supported by plain Cursor. With DictCursor, switch to access by field name
- **`dict(row)` conversion** — a plain Cursor returns a tuple, which does not convert via `dict()` directly; add compatibility handling

### Universal checks (for any database switch)

1. **Connection string and driver**: parameter format, port, charset (MySQL: prefer `utf8mb4`), driver library installed
2. **Transaction behavior**: are autocommit defaults identical? A mismatch means data silently never lands
3. **Case sensitivity**: MySQL on Linux is case-sensitive for table/field names by default; SQLite is not — "works locally, 'table not found' on the server" is usually this
4. **Data-type mapping**: actual storage types for booleans, timestamps, and JSON fields on both sides
5. **Concurrency and locking**: SQLite uses file locks with very weak write concurrency; MySQL uses row locks. Concurrency problems formerly masked by SQLite's single-writer nature change behavior after switching (and the reverse direction is even more dangerous — see the multi-instance lock-contention incident in Appendix E)
6. **Post-migration real testing is mandatory**: "it starts" is not "it's done" — actually test write paths, read paths, and business paths one by one (see chapter 6, §6.7)

### Other switching scenarios

- **MySQL → PostgreSQL**: placeholders `%s`→`$1` (driver-dependent), `AUTO_INCREMENT`→`SERIAL`, backticks→double quotes, `LIMIT x,y`→`LIMIT y OFFSET x`
- **OS switch (Windows→Linux)**: path separators, filename case sensitivity, line endings, file permissions, process management
- **Python / Node version switch**: dependency compatibility, syntax feature availability, standard-library behavior differences

---

## Appendix E: Historical Incident Log (server-scenario incidents)

These all actually happened — they are not hypothetical risks. Re-read before any similar operation.

**Scope note**: this appendix now holds only incidents that are **specific to the server scenario**.
Incidents whose lesson applies to any scenario were moved to their home chapters so that a
non-server task still sees them:

| Incident class | Home chapter |
|---|---|
| Switching a configuration value only half-way (missed consumers) | `06-code-self-test.md` §6.9 |
| Plaintext credentials left in chat logs | `10-project-archives.md` §10.4 |
| Frontend delivered display-only ("like a PowerPoint", never wired to the backend) | `07-frontend-verify.md` §7.5–7.6 |

### Incident 1: Enabling the firewall locked us out

**What happened**: UFW was enabled without allowing the SSH port first. The instant the firewall took effect it severed the active SSH connection, and the server became permanently unreachable.

**Root cause**: UFW's default policy rejects all inbound connections. It applies to existing connections the moment it is enabled — including the very SSH session in use.

**Correct procedure**:
```bash
ufw allow 22        # allow SSH first — MUST precede enable
ufw status          # confirm the rule is in place
ufw enable          # only then enable
```

**Derived rule**: firewall and SSH config changes are high-risk — run them alone, state the risk first, and keep a rollback path (console VNC access, a temporary cloud security-group allowance, an `at` scheduled job that auto-disables the firewall as a safety net).

### Incident 2: Fail2ban banned our own IP

**What happened**: after installing Fail2ban (anti-brute-force tool), misconfiguration classified our own IP as an attacker and banned it, locking us out of the server.

**Correct procedure**: whitelist your own IP first (`ignoreip` in `jail.local`), confirm, then enable.

### Incident 3: Multiple instances fighting over the SQLite lock froze the database

**What happened**: while reinstalling/restoring a service, old same-name/conflicting service units already existed under `/etc/systemd/system/`. After restoration, multiple gateway instances started simultaneously, all contending for the same SQLite database file lock — the database deadlocked and historical memory data was lost.

**Root cause**: SQLite uses file locks with very weak write concurrency; concurrent multi-process writes inevitably interlock. Leftover systemd units invisibly doubled the instance count.

**Correct procedure**: check for conflicts before reinstalling or restoring —
```bash
ls /etc/systemd/system/ | grep <service-name>
systemctl list-units --all | grep <service-name>
ps aux | grep <process-name>
```
Start only after confirming no duplicate or surplus instances. If leftovers are found, `systemctl disable` first and delete the old unit files.
