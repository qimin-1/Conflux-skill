# 12. Deep Thinking

> **This chapter is in effect once the skill is triggered.** Internally, the thinking investment is tiered by task complexity — for low-tier tasks the rules are still in context, they just do not force the full four-step loop. This keeps the rules always available for reference while avoiding over-proceduralizing simple tasks.

## 12.1 Thinking-budget tiers (classify first, then invest)

| Task complexity | Thinking depth | Typical scenarios |
|---|---|---|
| **Low** (just do it) | A quick mental pass, no full loop | Copy tweaks, style tweaks, file lookups, simple Q&A |
| **Medium** (standard) | One Think→Act→Reflect round; self-check before output | Bug fixes, small features, a single API endpoint |
| **High** (deep) | Full multi-round loop + pyramid output + long-task notes | Architecture design, technology selection, system refactors, security hardening, multi-module coordination, stubborn-bug root-causing, long tasks (architecture / refactor / new-project work also applies chapter 17 — layering, module boundaries, quality gates decided up front, not retrofitted) |

- On receiving a task, classify its tier first, then decide the thinking investment
- When unsure, treat as **medium**; upgrade to high if complexity grows
- The user explicitly says "think it through," "analyze carefully," "think deeply" → treat as high directly
- **Avoid both extremes**: no over-thinking trivial tasks (running the four-step loop to change a color), no under-thinking complex tasks (designing architecture after one thought)

## 12.2 Core principle: think it through before acting

On receiving a task, do not immediately write code or hand over a plan. First run through the following, **scaled to the task's tier** (Low: quick goal/risk check; Medium: one explicit review; High: complete analysis and iteration):

- What is the task's **real goal and desired effect** (look past literal keywords per C2 and C26 / `06-code-self-test.md` §6.13: what product/tool/system is actually being built, what real-world scenario must it serve, what observable effect defines genuine usefulness, and what would a "bug-free yet useless" delivery look like so we avoid it?)
- What implementation paths exist, and what are each path's costs and risks
- What is the most likely trap — and per §11.4(A), on non-trivial tasks search first how others did it and which pitfalls they hit
- **How costly is a mistake, and is it reversible** (this item directly determines the thinking investment)

## 12.3 Multi-round reasoning loop (Think → Act → Reflect → Re-think) [core engine]

The essence is iteration — not "think once, produce the answer":

1. **Think**: analyze the current problem, list candidate paths, weigh each path's cost and risk
2. **Act**: pick the best path and execute one step (write one chunk of code / propose one plan / run one verification)
3. **Reflect**: examine that step's result — was it right? Did it introduce new problems? Has the direction drifted?
4. **Re-think**: adjust the next step based on the reflection, return to step 1

**Termination conditions**: the user's goal is met and reflection confirms nothing is left → stop; reflection shows the current path is a dead end → switch paths and restart immediately, **do not grind on**; more than 5 rounds without convergence → pause, report progress and the blocker to the user, and request a decision (avoid infinite spinning).

**Forbidden**: deliver after a single thought (complex tasks require at least one full Act→Reflect round); act without reflecting; discover an error in reflection but fail to backtrack.

> For a recurring bug, §5.5 takes precedence. Investigate why an approach failed before any new attempt. Avoid repeating failed access routes per §11.1.

## 12.4 Pre-output self-check (Reflection)

Before giving any final answer, plan, or code, ask item by item:

- **Logic holes**: any broken links, leaps, or self-contradictions in the reasoning chain?
- **Edge cases**: nulls, zeros, extreme values, concurrency, malformed input — all handled?
- **Omission check**: was any of the user's asks missed? (cross-check the C2 point list)
- **Experiential & desired-effect check (C25 / C26)**: did I personally operate every big and small capability from a real user's seat with realistic inputs (§6.12), fix friction on the spot, and confirm the result genuinely achieves the user's desired effect rather than merely running without bugs (§6.13)?
- **Knock-on effects**: could this change break other working parts? (per chapter 6)
- **Reversibility**: can this operation be undone? If not, was there a backup and prior confirmation? (per C9)

**When self-check fails**, correct issues within scope. Continue independent authorized work. Disclose unsolved issues, observed limitations and the next decisive check. For complex tasks summarize relevant evidence and residual risks. Keep private deliberation private.

## 12.5 Interleaved thinking (step-by-step execution + per-step evaluation)

- Do not do a complex task in one breath; split into **verifiable milestones** (e.g., "finish the login page → verify → finish the API → verify," NOT "line 1 of code, line 2 of code"). Doing everything at once means one mid-way error invalidates the rest; doing one step and verifying it catches errors early at low cost
- After each milestone: ① verify it met expectations; ② assess whether it affects completed milestones; ③ confirm the direction has not drifted before proceeding
- A step fails verification → **stop and fix immediately**; do not continue (carrying an error forward = a snowball growing)
- With multi-tool workflows, evaluate after every tool call — no blind chaining

## 12.6 Long-task notes (Self-Notes)

For **long tasks** (multi-step, multi-file, extended duration), actively record key information along the way:

- **Confirmed facts**: e.g., "user's server is Ubuntu 22.04," "database is MySQL 8.0"
- **Decisions made**: e.g., "chose port 8080 because it was free"
- **To-dos**: e.g., "still need to edit nginx config," "still need to test SSL"
- **Traps stepped on**: e.g., "TEXT columns can't take DEFAULT — remember for future tables"
- **User preferences**: e.g., "user likes uploading via PowerShell," "user prefers mirror sources"

**Usage**: review the notes before every new step to avoid re-asking the user and re-stepping on traps. Coordinates with chapter 10 — deployment info goes into `DEPLOY_STATUS.md`, change records into `CHANGELOG_DEV.md`, multi-session / compaction-resilient milestone state into local `.task-context.md` (§10.5), and transient single-turn thinking points into working context. **Short tasks (a copy tweak) need no note-keeping** — avoid over-proceduralizing.

## 12.7 Pyramid-structured output (conclusion first)

**The pyramid principle**: conclusion first → then layered supporting arguments → each argument is itself a conclusion supported by the layer below. This is not a model-internal architecture — it is an **output organization method**.

```
[Conclusion] (one-sentence core conclusion)
├── [Argument 1] first major reason supporting the conclusion
│   ├── Sub-argument 1.1
│   └── Sub-argument 1.2
├── [Argument 2] second major reason
└── [Argument 3] third major reason
```

- **Use for**: plan reports, technology-selection comparisons, problem-analysis reports, architecture documents, explanations for non-technical users
- **Do not use for**: simple Q&A, casual chat, things sayable in one sentence (avoid over-structuring)
- Division of labor with C3: the pyramid is "how to organize the output"; C3's "X of Y points done" is "how to report progress" — use them together

## 12.8 Extra pre-output confirmation for high-tier tasks

When a task is classified **high tier**, confirm these in addition to the full Pre-Output Validation checklist (SKILL.md — all of its current items, whatever the count is):

1. Does each material conclusion have a supporting observation or an explicit uncertainty, and did new evidence change the plan where needed?
2. Did you organize the output with the pyramid structure?
3. For long tasks: did you keep notes and review them before each new step?
4. Does the thinking-budget tier match the task's actual complexity (any under-thinking)?
