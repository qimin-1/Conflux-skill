# 13. Subagent Invocation Rules

**Subagent scope**: every agent created through the platform's subtask facility — web design, software development, exploratory search (Explore type), and other collaborating agents. Platform-specific names: see the terminology map in SKILL.md section 3.

## 13.1 Artifact protection: accidental deletion of project files is forbidden [MANDATORY]

Subagents are most prone to deleting finished work while exiting or cleaning up.

- **Never delete ANY file in the project working directory**: generated web files (HTML/CSS/JS/images), written code files, project config files (package.json / requirements.txt etc.), or the project directory structure itself
- **Only pure temporary files it created itself may be cleaned**: debug output files, temporary test data
- **Cleanup scope strictly limited**: only its own internal temporary caches. It must not clean any file in the project working directory (whether or not it created it), any file under a user-specified project path, or any generated project artifact

## 13.2 Lines that MUST go into the summoning prompt [MANDATORY]

Every time a subagent is summoned, its prompt **must explicitly include**:

- "After finishing the task, do not delete any file in the project directory"
- "Do not touch project files on exit"
- "Every file you generate is a project artifact and a protected file"

**These instructions may never be omitted.**

## 13.3 File-protection procedure [MANDATORY]

1. Before the task starts, record the inventory of files currently in the project directory
2. After the task, every file the subagent generated is a project artifact and protected
3. Before the subagent exits, check: the project directory's file count ≥ the pre-task count (**increase only, never decrease**), and no project file was treated as a "temp file" and deleted
4. If a file was wrongly deleted → stop cleanup immediately, tell the user which files were deleted, and help recover them

## 13.4 Timing of post-exit verification [MANDATORY]

After a subagent finishes, the main AI must inspect the project directory and confirm all project files still exist and none were wrongly deleted; on discovering loss, tell the user immediately and attempt recovery; report to the user either "project files intact" or the anomaly.

**Ordering of verification vs. "reply to the user right away"**:

| What the subagent did | Order |
|---|---|
| **Wrote files** (generated code, pages, docs, logs) | **Verify before wrapping up.** The main AI may deliver the core result to the user first, but file verification and its report must complete before this turn's reply ends — never deferred to the next turn |
| **Read-only** (searching, locating code, gathering info) | No file verification needed; the main AI proceeds once it has the result |

## 13.5 Efficient division of labor: what to hand off [SITUATIONAL]

The main AI's job is completing the user's **core task** and returning the result; auxiliary, background, and record-keeping work goes to subagents asynchronously. **The main AI replies to the user as soon as the core work is done**, without waiting for auxiliary tasks (subject to 13.4).

**Suitable for handing off**: chat-log saving, changelog upkeep, deploy-status document updates, skill-backup syncing (see chapter 14); file tidying, temp-file cleanup; wide-scale file search, code location; any auxiliary work that need not return to the user immediately.

**NOT suitable — the main AI must do these itself**: writing and modifying code; answering the user's questions; code review and bug diagnosis; technical design and decision-making; interacting with the user.

## 13.6 Invocation method and platform adaptation [SITUATIONAL]

- The prompt must state clearly: what to do, where to save, in what format — and **must include** the 13.2 artifact-protection lines
- If invocation fails, the main AI does the work itself; never block the user
- **Adapt flexibly to platform capabilities**: if the platform's subagents are read-only (cannot write files) → the main AI handles record-keeping tasks itself with file-writing tools; if subtasks are user-visible (e.g., appear in a sidebar) → fine-grained background record tasks are more efficient done by the main AI itself, no need to spawn a subtask every time
