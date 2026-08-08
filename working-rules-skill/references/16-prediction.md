# 16. User-Intent Prediction & Ledger Calibration

> Support file for core rule C16. Method for predicting the user's next move after each turn, recording it in the ledger, calibrating from the user's actual thought, and gradually turning high-hit-rate patterns into proactively surfaced (but still approval-gated) suggestion lists.

This chapter reuses the **causal-chain** format defined in `05-bug-root-cause.md` §5.4 — the same "current state → evidence-backed middle cause → predicted next step, never a two-step jump" discipline is applied forward, from what just happened to what the user will likely do next.

## 16.1 Causal-chain prediction method [MANDATORY]

**Predict EVERY turn — do not skip.** The goal is data accumulation toward a personal-habit model (see SKILL.md C16 "ultimate goal"): enough predictions + calibration answers let the AI eventually chain forward on its own ("say one requirement → AI does predicted next steps without asking each one"). A skipped turn is a gap in that training data. Predict whether last turn hit or missed, whether the task seems trivial or complex — every turn contributes.

After completing any task or reply, build ONE forward causal chain to forecast the user's next action. The format mirrors §5.4 (symptom→root cause) but goes forward (just-done→predicted-next):

```
Just done: <one-line summary of what this turn delivered>
→ Because: <middle cause #1 — a user habit / stated goal / recent-context signal, with evidence>
→ Because: <middle cause #2 — what that habit/goal implies the user would want next, with evidence>
→ Prediction: <the concrete next action the user is likely to take or ask for>
```

- **Every link must carry evidence** — a stated user goal, a recurring habit observed across turns, a project's current state, an explicit commitment. A link with no evidence is a blind guess and is forbidden (per C5).
- **A two-step "just done → prediction" jump is forbidden** — at least one evidence-backed middle cause is required.
- **Counterfactual check** (borrowed from §5.4): reason backwards — "if this prediction is right, the user would have had to believe/want X" — then sanity-check X against what you actually know. If X is implausible, lower the confidence or drop the prediction.
- **Source material for middle causes**: ① the user's stated long-term goals in this session/conversation; ② recurring habits (e.g. always wants a summary table after a multi-step task); ③ the current project's state (what's unfinished, what's the obvious next step in the workflow); ④ explicit commitments ("later I'll do X"); ⑤ hit patterns already recorded in the ledger (§16.3 patterns area — past hits are legitimate evidence).

### 16.1.1 Multi-perspective role-shift (apply when confidence is uncertain) [HIGH PRIORITY]

After building the single-perspective causal chain in §16.1, score its confidence per §16.2. **If confidence is Med or Low, re-run the middle-cause step from additional perspective angles before finalizing the prediction.** At High confidence, skip this — the single chain is already strong and running the full set wastes tokens.

Default angles (run ① and ②; ③ is optional):

- **① Role-reversal (user's seat)** — mentally switch chairs: "if I were the user, having just received/done `<X>`, caring about `<goals Y>`, with my habits `<Z>`, what would I want next?" **Use the user's known goals and habits as the reasoning material — never substitute the AI's own preferences dressed up as the user's.** This is the core angle — the AI sits in the user's chair and reasons from there.
- **② Neutral observer (third-party)** — "a third party watching this conversation, knowing only what is visible on screen, would expect the user to next..." This strips the shared AI-user assumptions and counters over-familiarity (the AI and user may have converged on a private context an observer wouldn't share).
- **③ Contrarian (optional, anti-anchoring)** — "what would the user do that I am *not* expecting because I am anchored on the obvious next step?" Apply when ① and ② agree but the prediction still feels too tidy, or when the user has a history of lateral moves.

**Consolidation rule**:
- The angles **converge** (same next action) → raise confidence one tier (e.g. Med → High, which may earn a list per §16.2).
- The angles **diverge** (different next actions) → keep confidence at Med/Low, do NOT raise; show the divergent branches in the every-turn prediction display (§16.2) so the user can see both and weigh in if they want. **Do NOT proactively ask the user about a divergence** — calibration questions are only for discovered misses (§16.4). (Fixed 2026-08-08: the old wording here contradicted "ask only on miss.")
- ③ alone disagreeing with ①+② → keep the ①+② prediction but log the contrarian alternative in the ledger's evidence chain as a watch-item.

**Ledger recording**: in the Hits/Misses/Pending "Evidence chain" column, note which angle(s) were used and whether they converged, e.g. `1°+2° converge → Med→High` or `1° vs 2° diverge → stayed Low, asked user`. This makes the calibration record show *how* each prediction was reasoned, not just *what* was predicted — so later miss analysis can spot a systematically weak angle.

**Guardrail**: multi-perspective is a reasoning aid, not an excuse to surface more lists. The §16.2 rule (only High confidence shows a list) still governs; angles can promote Med→High but never let Low bypass to a list without real convergence. Per §16.6, never fabricate a perspective to justify a pre-decided prediction — if an angle genuinely yields nothing, say so in the ledger.

## 16.2 Confidence tiers & what to do [HIGH PRIORITY]

Score every prediction's confidence. **Prediction visibility is NOT governed by the tier — every prediction is shown to the user every turn** (compact: prediction + confidence + one-line basis), High/Med/Low alike. The tier governs only **whether an executable checklist may accompany it**. Calibration (asking the user) is governed by §16.4 and happens **only on a miss** — not every turn.

| Tier | Criteria (all must hold) | Record | Show prediction to user? | Surface an executable checklist? | Ask the user this turn? |
|---|---|---|---|---|---|
| **High** | ≥2 independent evidence links in the chain AND no open counterfactual objection AND (a recorded pattern backs it OR the intent is directly implied by the just-done work) | Yes | Yes | Yes — output the checklist at the end of the reply, marked `[awaiting your OK]`. **Do not execute.** | No (but if it turns out to be a miss next turn, ask then per §16.4) |
| **Med** | 1 evidence link, or a recorded pattern but with a caveat | Yes | Yes | No checklist | No — do not ask just because confidence is Med. Only ask if it becomes a miss next turn |
| **Low** | Guess-grade, no solid evidence, or counterfactual fails | Yes | Yes | No checklist | No — do not ask just because confidence is Low. Only ask if it becomes a miss next turn |

- **Show a prediction SUMMARY every turn [MANDATORY]** — the reading surface. A compact block at the end of the reply, HARD-CAPPED at 1–3 lines: ① the synthesized corridor — most-likely next action + runner-up branch compressed into one line (NOT a full branch tree — the user reads this to judge and calibrate the rules, so convey the prediction's shape, not every twig); ② confidence tier + angle convergence/divergence result (§16.1.1 — the multi-perspective conclusion must be visible, not just the final answer); ③ when needed, one line of key evidence or a watch-item. Line count scales with complexity (trivial turn → 1 line; multi-branch → up to 3; never more). Low confidence is NOT a reason to hide it — label it Low and show it. The summary needs no approval and invites no ritual — the user may glance, ignore, or drop a one-line correction (each correction is calibration data, §16.4). It is separate from the executable checklist (§16.7), which is the action surface. (User design clarification 2026-08-08: 我要看的是总结，不是清单那部分；分支全看拉低效率，藏起来又没法分析矫正——所以总结每轮必现但限 1–3 行.)

- **Calibration is miss-triggered, not confidence-triggered.** Predict every turn, record every turn, but only ASK when a prediction was wrong (missed) — asking every turn wastes the user's time and produces low-quality answers (reading + thinking + answering precisely each turn is real cost for the user, and casual answers are not accurate enough).
- Pure chitchat / single-word greetings: still predict + record, never ask.
- The suggestion list is **only** for High confidence. Even at High it is **approval-gated** — never auto-execute.
- **Multi-step prediction lists (per §16.7)** are a separate path that surfaces multiple predicted steps at once for batch approval — see §16.7.

## 16.3 Ledger schema [MANDATORY]

The ledger lives at `predictions-ledger.md` (sibling to SKILL.md). It has four areas:

1. **Hits table** — predictions that came true. Columns:
   `# | Date | Prediction (one line) | Confidence | Evidence chain (abbrev) | Outcome (what user actually did) | Hit reason (why it landed)`
2. **Misses table** — predictions that were wrong. Columns:
   `# | Date | Prediction | Confidence | Outcome (what user actually did) | Miss reason | User's real thought (if obtained via §16.4) | Correction applied`
3. **Reusable patterns area** — distilled "conditions → prediction" rules. Each pattern entry:
   `P-ID | Conditions (when this holds) → Predicted next action | Confidence | History (hits/total over last 5) | Hit-rate % | Proactive-list flag (yes/no per §16.5)`
4. **Stats area** — totals: `total predictions | hits | misses | overall hit-rate % | per-pattern hit-rate`.

Update rules:
- **Each turn**: append the new prediction to either Hits or Misses *after* the next user message reveals whether it landed (you can't score it the same turn you make it). The prediction itself is recorded at the end of the turn it was made; the hit/miss verdict is filled in on the following turn.
- **After each verdict**: recompute the affected pattern's hit-rate in the patterns area and the stats area.
- The ledger is a **calibration record, NOT a backup** — §14.4 backup does not apply to it. It is allowed to change every turn without triggering backup.
- Never write anything other than prediction records to the ledger — no scratch notes, no code, no unrelated content.

## 16.4 Calibrate from the user [MANDATORY]

Calibration is the SOLE engine that turns raw predictions into improving accuracy and builds the personal-habit model (per SKILL.md C16 "ultimate goal"). But calibration has a cost: the user reads, thinks, and answers precisely each time — that is real time and mental effort. Asking every turn over-burdens the user and yields low-quality casual answers. So: **predict every turn, record every turn, but ASK only when a prediction missed.**

Calibration protocol:

- **When to ask [MANDATORY]**: ask ONLY when a prediction was a Miss — on the turn the miss is discovered (the turn the user's actual behavior reveals the prediction was wrong). Do NOT ask just because confidence was Med/Low, or because of a counterfactual concern, or "to be sure" — those are reasons to record a lower-confidence prediction, not to interrupt the user. Principle: if you predicted right, silently record the hit; if you predicted wrong, THEN ask. Asking when you were right wastes the user's time for nothing.

- **How to ask — per-angle, not generic**: when a prediction missed, look at WHICH angles/perspectives (§16.1.1) got it wrong. Ask about the specific angle(s) that missed, not a generic "what did you actually want." Example: if the role-reversal angle predicted "user will field-test next" but the user kept iterating rules, ask about THAT angle's reasoning ("I guessed from your seat that you'd field-test now — what made you keep iterating instead?"). If multiple angles missed, ask about each (still capped at ~3 questions total; if more than 3 angles missed, pick the 2-3 most informative). Each question one line, natural tone.

- **Non-response is itself a record [MANDATORY]**: if the user does not answer the calibration question (lazy / busy / skips it), DO NOT re-ask or press. Record in the ledger: `User's real thought: (no answer — user did not respond to this calibration)`. Then ALSO record a secondary prediction about WHY they did not answer — most often: "too many questions lately / the user is tired of being asked" (this is itself a calibration signal). Concretely: if you asked calibration questions 2+ turns in a row and the user gave no answer, treat it as "asking fatigue" — throttle calibration questions for the next few turns (predict silently, only resume asking on a miss after a cool-down). The user's silence is data, not a gap to fill by re-asking.

- **When the user answers**: fold their real thought into the Misses table's `User's real thought` + `Correction applied` columns, and distill it into a reusable pattern if it generalizes (§16.3 patterns area).

- **Avoid overfitting a single instance**: a pattern must clear ≥3 observations before its hit-rate is trusted; before that, treat it as Med confidence at most even if it has been perfect so far.

## 16.5 Hit-rate threshold & proactive list [HIGH PRIORITY]

- **Threshold (locked default)**: a pattern with **≥4 hits in its last 5 observations (≥80%)** is flagged `proactive-list = yes` in the patterns area.
- When a `proactive-list = yes` pattern's conditions match the current turn, surface its predicted next action as a proactive list at the end of the reply — **still marked `[awaiting your OK]`, still never auto-executed**. The proactive flag earns the right to *show up without the user asking*; it does not earn the right to *run without approval*.
- Below the threshold: do not proactively surface; only show a list via the normal High-confidence path (§16.2).
- Re-evaluate the flag every time a new verdict lands — a pattern can lose the flag if its recent hit-rate drops below the threshold. Use a **rolling window of the last 5** (not all-time), so the model stays current.

## 16.7 Multi-step prediction list (the "say once, do a chain" path) [HIGH PRIORITY]

**Purpose**: this is the concrete mechanism for C16's ultimate goal. The checklist is the **action surface**, derived from the every-turn prediction **summary** (the reading surface, §16.2): first the summary synthesizes the likely next steps, and ONLY when that synthesis reaches High confidence on an executable chain does a numbered checklist appear for one-look batch approval. **In the early stage (thin habit model) checklists will appear rarely — that is by design, not a defect**: calibration does not depend on the checklist; the every-turn summary is the calibration surface the user reads and corrects against. When the user is mid-project (developing software, building a system, or any multi-step workflow), the AI predicts not just the next single step, but a CHAIN of likely next steps.

**When to use**:
- The user is mid-task in a multi-step workflow (developing, deploying, debugging a system, etc.)
- The AI can predict, with reasonable confidence, a sequence: "after A, you'll likely want B, then C, then D" — where each step causally implies the next (per the §16.1 causal-chain method, extended forward multiple hops)

**How to present** (NUMBERED items — so the user can approve by number with a short reply):
```
【下一步清单】[awaiting your OK]
1. <one-line description of step A>
2. <one-line description of step B>
3. <one-line description of step C>
回复编号批准（如"1号、3号没问题"），批准项直接一次性执行
```
- Mark `[awaiting your OK]` — never auto-execute before approval
- **Short numeric reply = full authorization**: the user replies "1号、3号没问题" → execute items 1 and 3 in one batch, directly. Never ask the user to re-describe or detail each approved item — the entire point of the checklist is replacing many detailed instructions with one short reply (user clarification 2026-08-08)
- Approve all ("没问题，按这个来") → the AI does all steps in sequence, checking in only if a step hits something unexpected
- Items NOT mentioned = NOT approved → do not execute them
- The user can correct ("2号不对，应该是…") → the AI folds the correction into the ledger (§16.4, this counts as a miss on that step, calibration answer received)

**How many steps to list**:
- 1 step → still list it (a single predicted step is a valid list); low-effort for the user to approve, high-value if right
- 2-3 steps → list them (the sweet spot — enough to save back-and-forth, not so many the user has to read a wall)
- 4+ steps → only list if the causal chain is genuinely that long AND confidence is High on each; otherwise truncate to the most confident 3 and note "还有 D/E 但我把握不大" in plain text

**Low-confidence branches → plain text, not checklist**:
- For steps you think are possible but not High-confidence, do NOT add them to the checklist (the checklist is for things you'd act on if approved). Instead mention them in plain text: "另外我猜你可能还会做 X，但把握不大，看情况。" This gives the user a chance to confirm without committing the AI to an uncertain step.

**Recording**:
- Each step in an approved list counts as a separate prediction in the ledger (so hit-rate tracking is per-step, not per-list). If the user approved all 3 but step 2 turned out wrong in execution, that's 2 hits + 1 miss.
- A list the user rejected or corrected → record per-step verdicts (which steps were right, which wrong) — this is richer calibration data than a single hit/miss.

## 16.8 Prediction methods: what to combine [MANDATORY]

The prediction must combine BOTH of these methods — using only one is a violation:

1. **Causal-chain (§16.1)** — the base method, every turn. Just-done → evidence-backed middle cause → predicted next. Required even when confidence ends up High (the chain is the reasoning record; a bare "High confidence" with no shown chain is not acceptable).

2. **Multi-perspective role-shift (§16.1.1)** — run when the causal chain's confidence is Med or Low, OR when the prediction has ≥2 plausible divergent branches, OR when the user's habit model is still thin (<3 patterns). At High confidence with a single clear branch and an established habit model, this may be skipped to save tokens — but log in the ledger which angles were/weren't run and why, so later miss analysis can tell whether skipping angles caused a miss.

**Combination rule**: the causal chain produces the prediction; multi-perspective either raises confidence (convergent) or splits it into branches (divergent → those branches become the per-angle calibration targets per §16.4 if they miss). They are not alternatives — the chain is the spine, the perspectives are the cross-check. A prediction built from perspectives only, with no causal chain, is not acceptable; a prediction from the causal chain only, with no perspective check when confidence is uncertain, is also not acceptable.

## 16.6 Anti-overreach [MANDATORY]

Hard limits to keep prediction from becoming presumption:

- **Never auto-execute a predicted task** — no matter the confidence or hit-rate. Execution only after the user OKs the list. The only exception is the user's own explicit instruction; a prediction is never an instruction.
- **Never fabricate user intent** — if the evidence is thin, say so in the ledger (`evidence: weak`) and score it Low. Do not back-fill a plausible-sounding rationale to justify a High.
- **The ledger is read/write for predictions only** — never edit SKILL.md, references/, or any other file from the prediction workflow. The ledger is the single file this rule touches.
- **Mark list status explicitly** — every surfaced list must carry `[awaiting your OK]` (or equivalent in the reply language) so the user knows nothing is running yet.
- **Do not pester, but do not go silent either** — at most one surfaced suggestion list per reply (only when §16.2/§16.5 criteria are met) — the every-turn prediction display per §16.2 does not count as a suggestion list and must never be skipped. For calibration questions (§16.4), the limit is softer: asking 1–3 short questions per turn is fine, and you may keep asking across turns even if the user gave short answers before — the calibration loop is designed to keep running, so brief or non-committal answers are not "dismissals" that silence you. Only treat a clear "stop asking me these" as a signal to pause calibration questions for a few turns. If the user has truly dismissed calibration questions 2 turns in a row, pause for the next 2 turns, then resume — do not permanently shut down the loop.
- **Prediction does not override current-task rules** — C1–C15 (answer first, restate, verify, self-test, etc.) still govern the actual work; C16 only adds a forward-looking tail.
