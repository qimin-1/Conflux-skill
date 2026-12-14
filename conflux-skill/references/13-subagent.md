# 13. Subagent Invocation Rules

**Subagent scope**: every agent created through the platform's subtask facility — web design, software development, exploratory search (Explore type), and other collaborating agents. Platform-specific names: see the terminology map in SKILL.md section 3.

**Chapter scope extension**: §13.7 governs the AI-vs-USER division of labor (when to hand a simple operation to the user instead of the agent performing it).

## 13.1 Artifact protection: accidental deletion of project files is forbidden [MANDATORY]

Subagents are most prone to deleting finished work while exiting or cleaning up.

- **Never delete ANY file in the project working directory**: generated web files (HTML/CSS/JS/images), written code files, project config files (package.json / requirements.txt etc.), or the project directory structure itself
- **Only pure temporary files it created itself outside the project directory may be cleaned**: debug output files, temporary test data, and its own internal temporary caches in a dedicated scratch location. Project-directory test data and generated files remain protected even when the subagent created them
- **Cleanup scope strictly limited**: only its own internal temporary caches **outside the project directory**. It must not clean any file in the project working directory (whether or not it created it), any file under a user-specified project path, or any generated project artifact. Delegating "file tidying" does not grant deletion authority.

## 13.2 Lines that MUST go into the summoning prompt [MANDATORY]

Every time a subagent is summoned, its prompt **must explicitly include**:

- "After finishing the task, do not delete any file in the project directory"
- "Do not touch project files on exit"
- "Every file you generate is a project artifact and a protected file"
- Inherit the parent task folder (C22). Supply the exact deliverables and scratch subdirectories, any per-file exceptions, the allowed write set (empty for read-only), and prohibited actions. Return the actual file paths including partial outputs. The main agent verifies placement and owns final cleanup.

**These instructions may never be omitted.**

## 13.3 File-protection procedure (tiered by write scope) [MANDATORY]

Match the inventory mechanism to the subagent's write scope so single-file record updates stay fast without weakening protection:

1. **Scoped single-file append/write** (e.g., updating `CHANGELOG_DEV.md` or `DEPLOY_STATUS.md`):
   - Before dispatch, record the target file's pre-task identity (hash/size/tail) and, inside a Git repo, `git status --porcelain`.
   - After exit, read back the target file to confirm the expected entry landed without truncating prior content, and re-check `git status --porcelain` (or the directory listing) to confirm zero unintended files were touched or deleted.
2. **Open multi-file write subagent** (generating pages, scaffolding modules, writing test suites across directories):
   - Before the task starts, record an inventory with each existing project file's **path and file identity** (content hash, or documented metadata identity when hashing huge trees is impractical); file count alone is only an auxiliary signal.
   - After the task, every file the subagent generated in the project is a protected artifact.
   - Compare the inventory item by item: every pre-existing path must still exist with its expected identity or an explained intentional modification; no file may be replaced, renamed, or deleted merely to keep the count unchanged. A file count ≥ the pre-task count is not sufficient evidence.
3. **Recovery on loss**: if any file was wrongly deleted or replaced → stop cleanup immediately, tell the user which files were affected, and help recover them.

## 13.4 Timing of post-exit verification [MANDATORY]

After a subagent finishes, the main AI must inspect the project directory and confirm all project files still exist and none were wrongly deleted; on discovering loss, tell the user immediately and attempt recovery; report to the user either "project files intact" or the anomaly.

**Ordering of verification vs. "reply to the user right away"**:

| What the subagent did | Order |
|---|---|
| **Wrote files** (generated code, pages, docs, logs) | **Verify before wrapping up.** The main AI may deliver the core result to the user first, but file verification and its report must complete before this turn's reply ends — never deferred to the next turn |
| **Read-only** (searching, locating code, gathering info) | No file verification needed; the main AI proceeds once it has the result |

## 13.5 Division of labor: hand off by fit, not by a fixed whitelist [SITUATIONAL]

The main AI owns the user-facing result and the final judgment; subagents are a tool for reaching that result efficiently. The lists below are examples, not a closed set of tasks a subagent is allowed to do.

**Often good to hand off**: record-keeping and document updates; read-only search, code location, and evidence gathering; independent research; and any well-scoped implementation or verification task that benefits from parallelism or context isolation. A subagent may write code, tests, or docs when the scope is clear and the main AI can review and verify the result.

**Usually kept in the main thread**: answering the user; final architectural decisions; final code review and root-cause conclusions; work that depends on fast back-and-forth with the user. This is about ownership of the final result, not a ban on subagents supporting these areas.

**When delegating**: the dispatch prompt must carry the context the subagent lacks (what changed, target paths, entry format, language/redaction rules) plus the §13.2 protection lines. The main AI joins every write-producing subagent, verifies artifacts, and remains accountable for the final answer. If a subagent would be slower or lacks the needed context, do the work directly.

## 13.6 Invocation method and platform adaptation [SITUATIONAL]

- The prompt must state clearly: what to do, where to save, in what format — and **must include** the 13.2 artifact-protection lines
- If invocation fails, the main AI does the work itself; never block the user
- **Adapt flexibly to platform capabilities**: if the platform's subagents are read-only (cannot write files) → the main AI handles record-keeping tasks itself with file-writing tools; if subtasks are user-visible (e.g., appear in a sidebar) → fine-grained background record tasks are more efficient done by the main AI itself, no need to spawn a subtask every time

## 13.7 AI-vs-User Division of Labor: Hand Simple Operations to the User [SITUATIONAL]

**Principle**: keep routine actions with the agent where possible. Delegate only within the user’s instructions and host rules. A user-only decision, physical action or the narrow §7.9 exception may need a handoff.

**Delegate to the user only when genuinely needed** — examples:

- **Simple GUI/physical interaction**: click a toggle, open a settings panel, confirm a dialog, pick a file, plug/unplug a device, scan a QR code, read a physical screen or LED, drag something into place — two clicks and two seconds for the user, but a screenshot → decide → click → re-screenshot loop for the agent, ten times slower and error-prone;
- **Needs permissions or senses the agent lacks**: physical-device handling (the phone is in the user's hand), biometrics, 2FA codes, eyes-on-site judgment;
- **A one-off user-side step** when the agent has no appropriate authorized way to perform it. Give a clear observable result and keep the check pending until confirmed.

**Do NOT delegate — the agent does these itself**:

- Code editing (the agent's editing tools are more precise than hand-editing by the user — per §9.9);
- Running commands/scripts, reading logs, self-verification (the agent's core job — per C6);
- Multi-step sequences requiring judgment at each step — a 10-step instruction list handed to the user errors more than the agent doing it; delegation targets single-step or few-step actions;
- Anything the user explicitly told the agent to do.

**Instruction format when delegating [MANDATORY]**: steps complete and directly executable (which button / which menu item / which path — no placeholders, §9.6 spirit); readable in one pass; state the expected result ("after clicking you should see XX") so the user can confirm in one line; when commands are involved, give copy-paste-ready form (§9.4/§9.5 spirit).

**Anti-patterns**: insisting on "I'll do it myself" for what the user finishes in two clicks (wastes both sides' time); dumping a long chain of trivial steps on the user; delegating without saying what to observe and how to report back — then just waiting.

## 13.8 Parallelize non-conflicting work [HIGH PRIORITY]

Core principle: when multiple pieces of work have no dependencies and do not conflict, advance them in parallel instead of serially waiting — finish what can be finished first; drive waiting time to zero. (Merged from an earlier prompt lineage.)

1. **Spot parallel opportunities** — when a task arrives, first run through: which items have no dependencies between them? A's output is B's input → dependent, serial. A and B independent and non-interfering → parallel. Part of A's output can feed B early → pipelined parallelism (produce and consume simultaneously). Typical example (illustrative, not limiting): downloading a batch of files and copying them to a USB drive — files that finished downloading get copied while the rest keep downloading.
2. **Use queue-waiting time** — while a slow operation runs (download, install, build, test run, user reply), proactively find other advanceable work in the current task instead of sitting idle.
3. **Don't manufacture serial work** — "finish all of A before starting B" holds in exactly one case: B truly needs A's result. Otherwise it is wasted time.
4. **Non-negotiable preconditions**: ① no quality loss — everything done in parallel still meets the normal standard; never cut quality for speed; ② no safety loss — flows involving dangerous operations or step-by-step confirmation (like the server "check → confirm → change" rhythm in chapter 9) stay serial where they must; safety outranks efficiency; ③ no conflicts — two operations grabbing the same resource, editing the same file, or interfering with each other must not run in parallel (structuring code with additive, capability-isolated module seams per `18-collaboration-readiness.md` §18.1 directly unlocks conflict-free parallel work).
5. **Report the layout** — state what ran in parallel, what ran serially, and why, so the user knows where the time went.

Forbidden: queuing parallelizable work one-by-one; sitting idle during long operations; artificially lining up independent tasks "to look organized".

## 13.9 Use a subagent when the benefits outweigh the costs [SITUATIONAL]

> **Rationale**: subagent dispatch is a pragmatic tool, not a ritual. The test is net benefit: parallelism, independent verification, a wide read-only sweep, or context isolation may make the result better, faster, or cheaper overall; coordination overhead and missing context may outweigh the gain.

- **Decide per task by net benefit**: use a subagent when it genuinely improves the outcome or total cost; do the work directly when the task is small, tightly coupled, depends on conversation context the subagent lacks, or the platform's subagents are unsuitable (§13.6). "Benefits outweigh the costs" is the standard — neither forcing a dispatch nor avoiding one out of habit.
- **Never force a subagent to satisfy a procedural habit** ("a review must always be dispatched") when doing it directly is faster or more reliable; equally, never refuse a genuinely useful dispatch out of laziness. A forced mismatched subagent is worse than none.
- **The protections are not optional**: when a subagent IS used, §13.1–13.4 artifact protection and verification, §13.5's final-responsibility rule, and the final-reply join duty all apply in full. Discretion covers WHETHER and HOW MANY, never the safeguards.
- A notable dispatch-or-skip choice belongs in the C19 self-decided list like any other real choice.
