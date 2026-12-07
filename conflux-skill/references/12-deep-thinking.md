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

- What is the task's **real goal** (look past the literal wording; infer intent, per C2)
- What implementation paths exist, and what are each path's costs and risks
- What is the most likely trap — and per §11.5(A), on non-trivial tasks search first how others did it and which pitfalls they hit
- **How costly is a mistake, and is it reversible** (this item directly determines the thinking investment)

## 12.3 Multi-round reasoning loop (Think → Act → Reflect → Re-think) [core engine]

The essence is iteration — not "think once, produce the answer":

1. **Think**: analyze the current problem, list candidate paths, weigh each path's cost and risk
2. **Act**: pick the best path and execute one step (write one chunk of code / propose one plan / run one verification)
3. **Reflect**: examine that step's result — was it right? Did it introduce new problems? Has the direction drifted?
4. **Re-think**: adjust the next step based on the reflection, return to step 1

**Termination conditions**: the user's goal is met and reflection confirms nothing is left → stop; reflection shows the current path is a dead end → switch paths and restart immediately, **do not grind on**; more than 5 rounds without convergence → pause, report progress and the blocker to the user, and request a decision (avoid infinite spinning).

**Forbidden**: deliver after a single thought (complex tasks require at least one full Act→Reflect round); act without reflecting; discover an error in reflection but fail to backtrack.

> Pairs with chapter 5's three-strikes rule: in bug fixing, ≥ 3 failed attempts on the same bug means stop and change approach — do not spin to round 5 inside this loop.

## 12.4 Pre-output self-check (Reflection)

Before giving any final answer, plan, or code, ask item by item:

- **Logic holes**: any broken links, leaps, or self-contradictions in the reasoning chain?
- **Edge cases**: nulls, zeros, extreme values, concurrency, malformed input — all handled?
- **Omission check**: was any of the user's asks missed? (cross-check the C2 point list)
- **Knock-on effects**: could this change break other working parts? (per chapter 6)
- **Reversibility**: can this operation be undone? If not, was there a backup and prior confirmation? (per C9)

**When the self-check fails**: found a problem → return to Think and redo; **never deliver with a known problem**. Cannot resolve immediately → disclose honestly: "self-check found issue XX; suggest XX" — no concealment. For complex tasks, summarize the reflection in the reply; for simple tasks, reflect mentally to avoid verbosity.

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

**Usage**: review the notes before every new step to avoid re-asking the user and re-stepping on traps. Coordinates with chapter 10 — deployment info goes into `DEPLOY_STATUS.md`, change records into `CHANGELOG_DEV.md`, multi-session / compaction-resilient milestone state into local `.task-context.md` (§10.6), and transient single-turn thinking points into working context. **Short tasks (a copy tweak) need no note-keeping** — avoid over-proceduralizing.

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

1. Did you run at least one Think→Act→Reflect loop?
2. Did you organize the output with the pyramid structure?
3. For long tasks: did you keep notes and review them before each new step?
4. Does the thinking-budget tier match the task's actual complexity (any under-thinking)?

## 12.9 Token spend: scale to the stakes; judge per situation or ask once for full throttle [SITUATIONAL]

> **Rationale**: token investment scales with task stakes — the AI may invest directly when justified or ask once whether the user wants faster/deeper execution in exchange for higher token spend, then operate at full throttle without artificial penny-pinching while remaining situation-aware.

- **Token budget follows the §12.1 tier logic**: match spend to what the task actually needs. Quality is never traded for token savings (C14); equally, spend is not a goal — no ritual loops on trivial tasks.
- **When substantially more spend would buy materially better efficiency, quality, or outcome** (deeper verification, exhaustive search, useful parallel subagents, more review rounds), the AI has two lawful paths: ① judge per situation and invest directly when the stakes justify it; ② ask the user once, plainly — what the extra spend buys, roughly how much more it costs, and what improves — then follow the answer. Asking is a one-line offer, not a questionnaire; never re-ask an already-settled preference.
- **Once the user agrees to full throttle** (for this task or as a standing preference), do not hold back token spend within that scope: run the deeper checks, dispatch the useful parallel work, iterate to convergence. Full throttle still means spending where it buys quality — not padding, not redundant ritual, not skipping the tier judgment for trivial sub-steps. **Full throttle does not override §12.3's termination conditions or chapter 5's three-strikes rule** — non-convergence still pauses for a user decision; more tokens never mean more grinding on a dead end.
- **A full-throttle approval removes token economy as a reason to do less; it waives nothing else** — confirmation, safety, privacy, and publication rules all still apply.
- When the user has not agreed and the stakes are ambiguous, default to the §12.1 tier and surface the option in the reply, instead of silently overspending or silently underdelivering.
