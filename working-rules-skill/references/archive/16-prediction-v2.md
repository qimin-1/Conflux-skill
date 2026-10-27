# 16. User-Intent Prediction & Model Calibration

> Support file for core rule C16. Method for predicting the user's next move after each turn, recording it in the ledger, and — the 2026-09-09 redesign's centerpiece — maintaining a durable **user model** (`user-model.md`, §16.10) of WHY the user chooses what they choose: goals, values, traits, patterns, aversions. The ledger tests predictions; the model is what actually learns the person. High-hit-rate patterns become proactively surfaced (but still approval-gated) suggestion lists.

This chapter reuses the **causal-chain** format defined in `05-bug-root-cause.md` §5.4 — the same "current state → evidence-backed middle cause → predicted next step, never a two-step jump" discipline is applied forward, from what just happened to what the user will likely do next.

## 16.1 Causal-chain prediction method [MANDATORY]

**Predict EVERY turn — do not skip.** The goal is data accumulation toward the user model (§16.10; see SKILL.md C16 "ultimate goal"): enough predictions + calibration answers let the AI eventually chain forward on its own ("say one requirement → AI does predicted next steps without asking each one"). A skipped turn is a gap in that training data. Predict whether last turn hit or missed, whether the task seems trivial or complex — every turn contributes.

After completing any task or reply, build ONE forward causal chain to forecast the user's next action. The format mirrors §5.4 (symptom→root cause) but goes forward (just-done→predicted-next):

```
Just done: <one-line summary of what this turn delivered>
→ Because: <middle cause #1 — a user habit / stated goal / recent-context signal, with evidence>
→ Because: <middle cause #2 — what that habit/goal implies the user would want next, with evidence>
→ Prediction: <the concrete next action the user is likely to take or ask for>
```

- **Every link must carry evidence** — a stated user goal, a recurring habit observed across turns, a project's current state, an explicit commitment. A link with no evidence is a blind guess and is forbidden (per C5).
- **A two-step "just done → prediction" jump is forbidden** — at least one evidence-backed middle cause is required.
- **Model-first, two-phase [MANDATORY]** (mirrors the reason-to-retrieve → reason-to-predict split that measurably beats direct prediction): **① Locate** — which active goal in the user model's goal tree (§16.10 section C) does the just-done work serve, and which other model entries (values B / patterns D / traits E / aversions F) bear on this situation? Cite the entry IDs. No matching entry → write `model-gap: <what's missing>` in the evidence chain — a gap is honest; a fabricated cause is not. **② Predict** — first the *intent* (what the user wants to be true next), then concretize into the action item(s). Predicting a surface action without locating the goal it serves is the same two-step jump this section forbids — and is the main historical source of misses.
- **Counterfactual check** (borrowed from §5.4): reason backwards — "if this prediction is right, the user would have had to believe/want X" — then sanity-check X against what you actually know. If X is implausible, lower the confidence or drop the prediction.
- **Source material for middle causes**: ① the user's stated long-term goals in this session/conversation; ② recurring habits (e.g. always wants a summary table after a multi-step task); ③ the current project's state (what's unfinished, what's the obvious next step in the workflow); ④ explicit commitments ("later I'll do X"); ⑤ **entries in the user model `user-model.md` (§16.10)** — the goal tree, values, patterns, traits; a model entry with a confirmation history is the strongest middle-cause evidence available. Fresh session material (①–④) that proves durable gets distilled INTO the model (§16.10.2), so over time ⑤ absorbs the rest.

### 16.1.1 Multi-perspective role-shift (apply when confidence is uncertain) [HIGH PRIORITY]

After building the single-perspective causal chain in §16.1, score its confidence per §16.2. **If confidence is Med or Low, re-run the middle-cause step from additional perspective angles before finalizing the prediction.** At High confidence, skip this — the single chain is already strong and running the full set wastes tokens.

Default angles (run ① and ②; ③ is optional):

- **① Role-reversal (user's seat)** — mentally switch chairs: "if I were the user, having just received/done `<X>`, caring about `<goals Y>`, with my habits `<Z>`, what would I want next?" **Use the user's known goals and habits as the reasoning material — never substitute the AI's own preferences dressed up as the user's.** This is the core angle — the AI sits in the user's chair and reasons from there.
- **② Neutral observer (third-party)** — "a third party watching this conversation, knowing only what is visible on screen, would expect the user to next..." This strips the shared AI-user assumptions and counters over-familiarity (the AI and user may have converged on a private context an observer wouldn't share).
- **③ Contrarian (optional, anti-anchoring)** — "what would the user do that I am *not* expecting because I am anchored on the obvious next step?" Apply when ① and ② agree but the prediction still feels too tidy, or when the user tends to move laterally.

**Consolidation rule**:
- The angles **converge** (same next action) → raise confidence one tier (e.g. Med → High, which may earn a list per §16.2).
- The angles **diverge** (different next actions) → keep confidence at Med/Low, do NOT raise; show the divergent branches in the every-turn prediction display (§16.2) so the user can see both and weigh in if they want. **Do NOT proactively ask the user about a divergence** — calibration questions are only for discovered misses (§16.4). (Fixed 2026-08-08: the old wording here contradicted "ask only on miss.")
- ③ alone disagreeing with ①+② → keep the ①+② prediction but log the contrarian alternative in the ledger's evidence chain as a watch-item.

**Ledger recording**: in the Hits/Misses/Pending "Evidence chain" column, note which angle(s) were used and whether they converged, e.g. `1°+2° converge → Med→High` or `1° vs 2° diverge → stayed Low, asked user`. This makes the calibration record show *how* each prediction was reasoned, not just *what* was predicted — so later miss analysis can spot a systematically weak angle.

**Guardrail**: multi-perspective is a reasoning aid, not an excuse to surface more lists. The §16.2 rule (only High confidence shows a list) still governs; angles can promote Med→High but never let Low bypass to a list without real convergence. Per §16.8, never fabricate a perspective to justify a pre-decided prediction — if an angle genuinely yields nothing, say so in the ledger.

## 16.2 Confidence tiers & what to do [HIGH PRIORITY]

Score every prediction's confidence. **Every turn surfaces the same numbered prediction list regardless of tier** — 2–3 items, each tagged with its confidence (High/Med/Low). Since the 2026-08-21 redesign the tier no longer decides *whether* a list appears (it always does); it only orders the items and informs the ledger treatment. Calibration (asking the user) is governed by §16.4 and happens **only on a clean Miss** (Partial ≠ Miss, §16.3.1) — not every turn.

| Tier | Criteria (all must hold) | Record | Placement in the every-turn list | Ask the user this turn? |
|---|---|---|---|---|
| **High** | ≥2 independent evidence links in the chain AND no open counterfactual objection AND (a recorded pattern backs it OR the intent is directly implied by the just-done work) | Yes | Listed — placed first (第一件), tagged (High) | No (but if it turns out to be a miss next turn, ask then per §16.4) |
| **Med** | 1 evidence link, or a recorded pattern but with a caveat | Yes | Listed — ordered by likelihood, tagged (Med) | No — do not ask just because confidence is Med. Only ask if it becomes a miss next turn |
| **Low** | Guess-grade, no solid evidence, or counterfactual fails | Yes | Listed — tagged (Low), shown so the user can correct it | No — do not ask just because confidence is Low. Only ask if it becomes a miss next turn |

- **Show the numbered prediction LIST every turn [MANDATORY]** — the reading+action surface. 2–3 items rendered as a compact 3-column TABLE (事项 | 置信度 | 内容), one row per item (item 1 / item 2 / item 3), the whole list marked `[awaiting your OK]`. You MAY prepend ONE corridor-synthesis line (most-likely next action + one-line why, including angle convergence/divergence, §16.1.1) hard-capped at 1 line. Low confidence is NOT a reason to hide an item — tag it (Low) and list it so the user can correct it. The list needs no approval to be shown, only to be executed. The user may glance, ignore, approve by number, or drop a one-line correction (each correction is calibration data, §16.4). (User redesign 2026-08-21, overriding the earlier 2026-08-08 clarification.)

- **Calibration is miss-triggered, not confidence-triggered.** Predict every turn, record every turn, but only ASK when a prediction was wrong (missed) — asking every turn wastes the user's time and produces low-quality answers (reading + thinking + answering precisely each turn is real cost for the user, and casual answers are not accurate enough).
- Pure chitchat / single-word greetings: still predict + record (tally-grade) and still show the list — items may be simple (e.g., 继续聊 / 转去做某事); never ask.
- The numbered list appears **every turn at every confidence tier** (user redesign 2026-08-21). It is always **approval-gated** — never auto-execute, at any confidence.
- **List mechanics, approve-by-number semantics, and per-item ledger recording: §16.6.**

## 16.3 Ledger schema, verdicts, and compaction [MANDATORY]

The ledger lives at `predictions-ledger.md` (sibling to SKILL.md). Its sections mirror the template exactly — **Stats / Hits / Partials / Misses / Pending / Calibration-question queue** — plus a write-only raw archive at `predictions-archive/archive.md` (§16.3.4). **The ledger is deliberately thin** (redesign 2026-09-09): each full-grade row records the prediction, its confidence, **the model entries cited** (IDs from `user-model.md`, or `model-gap`), and the verdict. Everything durable about the user — patterns, motives, traits — lives in the user model (§16.10), not the ledger; reusable patterns moved there (section D).

### 16.3.1 Verdicts: three tiers + anti-inflation [MANDATORY]

Every scored prediction gets exactly one verdict:

| Verdict | Criterion | Worked example |
|---|---|---|
| **Hit** | The user's actual next move matches BOTH the predicted intent and the predicted action (wording may differ) | Predicted "user will ask to deploy the verified fix to the server"; user says "deploy it to the server" → Hit |
| **Partial** | Intent/direction matches but the object, scope, or order differs | Predicted "deploy next"; user first asks for a regression run, deploy postponed → Partial |
| **Miss** | The actual move is a different direction entirely | Predicted "deploy"; user pivots to renaming the product → Miss |

**Applying verdicts to the numbered list (user redesign 2026-08-21)**: each listed item is a discrete predicted next-action, scored per-item — ① user picks an item (names it or gives its number) → that item is a **Hit** (the selection is the confirmation; record the chosen numbers in Outcome); ② user modifies an item before approving → **Partial**; ③ user approves nothing and does something NOT on the list → **Miss**: record the actual action in Outcome — this is the "none of the three were chosen" case, and it still enters the ledger, never skipped; ④ user approves some items AND raises a new off-list matter → the approved items score Hit, and the off-list matter becomes the next turn's prediction.

The AI is both player and referee, so the refereeing gets hard rules against grade inflation:

- **Quote-or-downgrade**: a Hit claimed for a pattern currently at 3/5 or 4/5 in its window (near the §16.5 proactive threshold; patterns live in `user-model.md` section D) must quote a fragment of the user's actual message in the Outcome column as evidence; if nothing quotable matches, score Partial instead.
- **Partial never counts toward the proactive threshold** (§16.5) — only clean Hits do.
- **Torn between two verdicts → take the lower one** (order: Hit > Partial > Miss).

### 16.3.2 Tiered recording: full-grade vs tally-grade [MANDATORY]

Predicting and the 1–3-line summary stay EVERY turn (§16.2 unchanged). Only the **ledger write** is tiered:

- **Full-grade** (a table row, Pending → verdict next turn): turns that produced a deliverable, advanced a multi-step task, or surfaced a checklist — the only predictions eligible to become patterns.
- **Tally-grade** (Stats counters only): trivial turns — chitchat, one-line factual Q&A, quick lookups. Increment `Tally-grade predictions` (+ `Tally hits` if it landed); no table row, no evidence chain, never becomes a pattern. Rationale: these predictions are never calibrated anyway; full bookkeeping on them is pure cost, and the habit-data goal loses nothing.
- **When unsure which grade → full-grade.**

### 16.3.3 Stats: increment-only + value metrics [MANDATORY]

- Update Stats by **increment** (+1 the affected counter as each verdict lands). Recomputing totals from the tables is forbidden — slow and error-prone.
- **Value metrics** (the real measure of C16's worth — hit-rate alone rewards trivially-true predictions):
  - `Checklist approval rate` = items approved ÷ items surfaced (outcome metric #1)
  - `Interaction savings` = count of batch-approved items executed (each ≈ one saved back-and-forth turn; outcome metric #2)
  - `Model updates` / `Model gaps filled` = how much each period taught the model (learning metric — a week of predictions that updates nothing in the model means the loop is idling)
  - Hit-rate remains a **process** metric only.

### 16.3.4 Rolling window + write-only raw archive [MANDATORY]

- **Active window**: Hits + Partials + Misses hold at most the **most recent 30 full-grade records combined** (Pending exempt until its verdict lands).
- **Compaction, on overflow**: ① confirm the oldest record's durable lesson already lives in the user model — its cited entries' windows/tallies updated, any distilled pattern written to model section D (distillation must be complete BEFORE the row leaves the active ledger); ② append the row **verbatim, unmodified** to `predictions-archive/archive.md` under the matching section; ③ delete the row from the active ledger; ④ +1 `Archived records` in Stats.
- **The archive is write-only for the AI**: append during compaction — never read it back into context, never summarize or mine it. It exists solely so the user can audit raw history and make judgment calls BY HAND (re-derive patterns, audit verdict inflation, redesign thresholds). All machine-usable value was folded into the user model BEFORE rotation, so the AI never needs the archive. Reading it = violation (enforced in §16.8).

Other update rules (unchanged in spirit):
- Full-grade prediction → recorded as a **Pending** row at the end of the turn it was made; the verdict is filled the following turn, moving the row to Hits / Partials / Misses.
- The ledger is a **calibration record, NOT a backup** — §14.4 does not apply; it may change every turn.
- Never write anything other than prediction records to the ledger; never write anything other than rotated rows to the archive.

### 16.3.5 Patterns: structured conditions + merge rule [MANDATORY]

**Patterns live in `user-model.md` section D** (moved there 2026-09-09 — they are durable knowledge about the person, not per-turn test data). Free-prose conditions either never match or misfire — every pattern condition MUST use the structured trigger form:

```
WHEN <task type> AND <project phase> AND <signal>  →  <predicted next action>
e.g. WHEN deploy-type task AND change verified locally AND user earlier asked to try it locally first
     → user will ask to push the same change to the server
```

- Columns: `P-ID | WHEN-condition → Predicted action | Confidence | Window (last 5 verdicts, e.g. H,H,P,M,H) | Clean-hit rate % | Proactive flag`
- **A pattern must name its motive** where known: append `(serves: <B/C entry ID>)` — a pattern tied to a value or goal transfers to new situations; a bare stimulus-response line does not.
- **Merge rule** (mirrors §14.1 dedup): same predicted action + overlapping conditions → merge into ONE pattern (union the conditions, keep the longer history). Run this check every time a new pattern is distilled — pattern proliferation is the same disease as rule duplication.
- ≥3 observations before a pattern's rate is trusted (§16.4 unchanged).

## 16.4 Calibrate: repair the model on every Miss; ask the user only on a Miss [MANDATORY]

Calibration is the SOLE engine that turns raw predictions into improving accuracy and builds the user model (per SKILL.md C16 "ultimate goal"). It runs on **two channels**:

**Channel 1 — model repair, on EVERY Miss, silent and mandatory**: before anything else, diagnose the miss against `user-model.md` — which cited entry was **wrong**? which was **stale** (goal tree out of date)? which was **missing** (the `model-gap` the chain flagged, or one it should have flagged)? Apply the fix (correct / supersede / add the entry, with this miss as evidence) and note it in the Misses row's `Model repair applied` column. **A miss that repairs nothing is wasted data** — the point of recording misses is that each one falsifies part of the model. Costs the user nothing.

**Channel 2 — asking the user**: has a real cost — the user reads, thinks, and answers precisely each time. Asking every turn over-burdens the user and yields low-quality casual answers. So: **predict every turn, record every turn, but ASK only when a prediction missed.**

Calibration protocol:

- **When to ask [MANDATORY]**: ask ONLY when a prediction was a Miss — on the turn the miss is discovered (the turn the user's actual behavior reveals the prediction was wrong). Do NOT ask just because confidence was Med/Low, or because of a counterfactual concern, or "to be sure" — those are reasons to record a lower-confidence prediction, not to interrupt the user. Principle: if you predicted right, silently record the hit; if you predicted wrong, THEN ask. Asking when you were right wastes the user's time for nothing. A **Partial** verdict (§16.3.1) is NOT a Miss — record it silently with its lesson; questions are reserved for clean Misses only.

- **How to ask — per-angle and at the MOTIVE level, not generic**: when a prediction missed, look at WHICH angles/perspectives (§16.1.1) got it wrong. Ask about the specific angle(s) that missed, not a generic "what did you actually want." Example: if the role-reversal angle predicted "user will field-test next" but the user kept iterating rules, ask about THAT angle's reasoning ("I guessed from your seat that you'd field-test now — what made you keep iterating instead?"). If multiple angles missed, ask about each (still capped at ~3 questions total; if more than 3 angles missed, pick the 2-3 most informative). **Probe what the user was optimizing / why X over Y** — an action-level answer ("I wanted to do Z") expires with the task; a motive-level answer ("I always finish rule-tuning before field tests") becomes a durable model entry. Each question one line, natural tone.

- **Non-response is itself a record [MANDATORY]**: if the calibration question goes unanswered, DO NOT re-ask or press. Record it as unanswered, and ALSO record a secondary prediction about WHY it went unanswered — this is itself a calibration signal. Concretely: if calibration questions were asked 2+ turns in a row and went unanswered, treat it as asking fatigue — throttle them for the next few turns (predict silently, only resume asking on a miss after a cool-down). Silence is data, not a gap to fill by re-asking.

- **When the user answers**: fold their real thought into the Misses table's `User's real thought` + `Model repair applied` columns, AND write it into `user-model.md` as an evidence-backed entry (quote + date) — motives/values → section B, goal corrections → C, habits → D (as or toward a pattern), style → E, irritations → F. A calibration answer is the most valuable data C16 ever collects; leaving it only in the ledger (where it rotates out after 30 records) was the old design's central flaw.

- **Avoid overfitting a single instance**: a pattern must clear ≥3 observations before its hit-rate is trusted; before that, treat it as Med confidence at most even if it has been perfect so far.

## 16.5 Hit-rate threshold & proactive list [HIGH PRIORITY]

- **Threshold (locked default)**: a pattern with **≥4 clean Hits in its last 5 observations (≥80% — Partial does not count, per §16.3.1)** is flagged `proactive-list = yes` in `user-model.md` section D.
- Since the 2026-08-21 redesign shows a numbered list EVERY turn, the proactive flag no longer controls *visibility* (everything is visible). It now earns **priority placement**: when a `proactive-list = yes` pattern's conditions match the current turn, its predicted next action takes the **第一件 (top) slot** and is marked as a proven pattern. It still does NOT earn the right to *run without approval* — every item stays `[awaiting your OK]`.
- Below the threshold: the item still appears (the list is every-turn) but takes a normal confidence-ordered slot with no proven-pattern priority.
- Re-evaluate the flag every time a new verdict lands — a pattern can lose the flag if its recent hit-rate drops below the threshold. Use a **rolling window of the last 5** (not all-time), so the model stays current.
- **Memory sync on flag change (C15 bridge)**: when a pattern gains or loses the proactive flag, surface a one-line suggestion — marked `[awaiting your OK]` — to write that pattern (plus the B/C motive entry it serves) into whatever memory system C15 discovery found available in this environment. C15 forbids unprompted writes, so the sync itself is approval-gated. Purpose: the user model is this system's only transferable asset — synced entries survive machine/platform changes, and C15 queries pull them back in a fresh environment.

## 16.6 Multi-step prediction list (the "say once, do a chain" path) [HIGH PRIORITY]

**Purpose**: this is the concrete mechanism for C16's ultimate goal, and since the 2026-08-21 redesign it is the **every-turn default**, not a gated special path. The numbered list is BOTH the reading surface and the action surface (§16.2): every turn ends with 2–3 predicted next actions, and the user drives execution by replying with item numbers. Mid-project, the items typically form a causal CHAIN (A→B→C, each step implying the next); in lighter turns they may be independent likely moves.

**When to use**: EVERY turn (the list is the standard surface, §16.2). Build the items with the §16.1 causal-chain method; mid-project, prefer a genuine chain where each step causally implies the next, and order the items accordingly.

**How to present** — a compact 3-column TABLE, one row per item, so the three items read as clean columns, not a crammed blob (user clarification 2026-08-21). Keep each item's 内容 to ONE short clause — the reasoning lives in the ledger, not the display:
```
【下一步清单】[awaiting your OK]
| 事项 | 置信度 | 内容 |
|------|--------|------|
| 第一件 | High | <短描述> |
| 第二件 | Med | <短描述> |
| 第三件 | Low | <短描述> |
```
- Mark `[awaiting your OK]` — never auto-execute before approval
- **Do NOT print an approval-instruction line** — the user already knows how to approve; show the table and wait. They reply with numbers, a correction, or a brand-new task, entirely at their discretion (user clarification 2026-08-21)
- **Short numeric reply = full authorization**: the user replies "1 and 3 are fine" → execute items 1 and 3 in one batch, directly. Never ask the user to re-describe or detail each approved item — the entire point of the checklist is replacing many detailed instructions with one short reply (user clarification 2026-08-08)
- Approve all ("fine, go with this") → the AI does all steps in sequence, checking in only if a step hits something unexpected
- Items NOT mentioned = NOT approved → do not execute them
- The user can correct ("item 2 is wrong — it should be …") → the AI folds the correction into the ledger AND the model (§16.4, this counts as a miss on that step, calibration answer received)

**How many items to list**: target **2–3 items** every turn (the user's requested range). If only one strong next action exists, still add a plausible runner-up tagged (Low) rather than listing a single item. If a genuine chain exceeds 3, truncate to the most confident 3 and note the remaining lower-confidence items in plain text.

**Low-confidence branches → still listed, tagged (Low)**:
- Under the every-turn-list design, a plausible-but-uncertain next action is listed and tagged (Low) rather than hidden in prose — hiding it removes the user's chance to correct it. The (Low) tag tells the user it is a guess; approving it is still their explicit choice. Reserve plain text ONLY for items beyond the 3-item cap.

**Recording** (per §16.3.1 list verdicts):
- Each listed item counts as a separate prediction in the ledger (hit-rate tracked per-item, not per-list). Picked items = Hits (record the chosen numbers); a modified item = Partial.
- The user approves NOTHING and does something off-list → score the set a **Miss** and record the actual action — the "none of the three were chosen" case is calibration data and is NEVER skipped.
- An approved item that turns out wrong DURING execution is an execution miss on that item — record it per-item.

## 16.7 Prediction methods: what to combine [MANDATORY]

The prediction must combine BOTH of these methods — using only one is a violation:

1. **Causal-chain (§16.1)** — the base method, every turn. Just-done → evidence-backed middle cause → predicted next. Required even when confidence ends up High (the chain is the reasoning record; a bare "High confidence" with no shown chain is not acceptable).

2. **Multi-perspective role-shift (§16.1.1)** — run when the causal chain's confidence is Med or Low, OR when the prediction has ≥2 plausible divergent branches, OR when the user model is still thin (<3 patterns in section D). At High confidence with a single clear branch and an established user model, this may be skipped to save tokens — but log in the ledger which angles were/weren't run and why, so later miss analysis can tell whether skipping angles caused a miss.

**Combination rule**: the causal chain produces the prediction; multi-perspective either raises confidence (convergent) or splits it into branches (divergent → those branches become the per-angle calibration targets per §16.4 if they miss). They are not alternatives — the chain is the spine, the perspectives are the cross-check. A prediction built from perspectives only, with no causal chain, is not acceptable; a prediction from the causal chain only, with no perspective check when confidence is uncertain, is also not acceptable.

## 16.8 Anti-overreach [MANDATORY]

Hard limits to keep prediction from becoming presumption:

- **Never auto-execute a predicted task** — no matter the confidence or hit-rate. Execution only after the user OKs the list. The only exception is the user's own explicit instruction; a prediction is never an instruction.
- **Never fabricate user intent** — if the evidence is thin, say so in the ledger (`evidence: weak`) and score it Low. Do not back-fill a plausible-sounding rationale to justify a High. The same bar binds the model: **never write a horoscope-grade entry** — flattering, unfalsifiable, evidence-free personality claims are forbidden; every `user-model.md` entry needs a quote/observation + date, and a contradicted entry gets superseded, never averaged (§16.10.2).
- **The prediction workflow touches exactly three files**: the user model `user-model.md` (read/write, evidence-backed entries only), the ledger `predictions-ledger.md` (read/write, prediction records only), and `predictions-archive/archive.md` (append-only, during §16.3.4 compaction). Never edit SKILL.md, references/, or any other file from the prediction workflow.
- **The raw archive is write-only** — never read `predictions-archive/` into context, never summarize or mine it. It is the user's raw data for MANUAL audits and decisions (§16.3.4); every machine-usable aggregate was already folded into the user model before rotation.
- **Mark list status explicitly** — every surfaced list must carry `[awaiting your OK]` (or equivalent in the reply language) so the user knows nothing is running yet.
- **Do not pester, but do not go silent either** — exactly ONE numbered prediction list per reply — the every-turn list per §16.2, never zero and never two. For calibration questions (§16.4), the limit is softer: asking 1–3 short questions per turn is fine, and you may keep asking across turns even if the user gave short answers before — the calibration loop is designed to keep running, so brief or non-committal answers are not "dismissals" that silence you. Only treat a clear "stop asking me these" as a signal to pause calibration questions for a few turns. If the user has truly dismissed calibration questions 2 turns in a row, pause for the next 2 turns, then resume — do not permanently shut down the loop.
- **Prediction does not override current-task rules** — C1–C15 (answer first, restate, verify, self-test, etc.) still govern the actual work; C16 only adds a forward-looking tail.

## 16.9 Deployment note: keep C16 alive by engineering injection [HIGH PRIORITY]

A rule that is not in context cannot demand its own loading — "always load the prediction rule" written as a rule is a dead loop (the executor edition's deployment doc identifies exactly this failure mode). C16's continuity is therefore solved at DEPLOY time, not at run time:

1. Write a 3-line C16 digest into the platform's always-on instructions file (e.g. `AGENTS.md` / custom instructions): ① predict every turn + show the numbered list; ② user model at `<skill dir>/user-model.md` (cite entries in every prediction; repair on every miss) and ledger at `<skill dir>/predictions-ledger.md`, tiered recording per §16.3; ③ full method in `references/16-prediction.md` (read it whenever a checklist, calibration, or model update is due).
2. The digest guarantees prediction continuity in sessions where the skill was never explicitly invoked; the skill remains the authoritative full method — on conflict, the skill wins.
3. If the skill directory or ledger path moves, update the digest in the same change (per §14.4 sync discipline).

## 16.10 The user model: schema & update discipline [MANDATORY]

**Model the person, not the events.** Task flow-logs (what was predicted, what work was done) only ever predict repeats of identical situations; they never capture WHY the user chooses what they choose, so accuracy plateaus — exactly the failure that motivated this design. The user model stores the **generative layer** — goals, values, traits — from which next actions can be derived even in situations never seen before. External grounding for this design: ① memory that stores *interpretations/reasoning traces* measurably outperforms raw event logs at next-action prediction (NAP/LongNAP ablation: removing reasoning ≈ −19%); ② production profile systems split **static anchors** from **live behavioral facts** with different update cadences (two-layer profile); ③ BDI (belief–desire–intention): stable desires and values predict surface actions better than action history alone.

### 16.10.1 File & schema

`user-model.md`, sibling to SKILL.md. Six sections + a gap queue; **every entry**: `ID | statement | evidence (quoted words or observed behavior + date; ≥1 required) | confidence (High/Med/Low) | last-confirmed`.

| Section | Holds | Cadence |
|---|---|---|
| **A. Identity anchors** | Role, background, environment, languages, expertise level | Static — rarely changes |
| **B. Values & decision drivers** | What the user optimizes and trades off: speed vs quality, cost sensitivity, control vs delegation, risk attitude, quality bar, autonomy granted to the AI | Slow — the motive layer, most predictive section |
| **C. Goal tree** | Long-term goals → active projects → current phase → open loops (未闭环事项) | **Live — refresh every session**; §16.1 phase ① anchors here |
| **D. Behavioral patterns** | WHEN→action rows per §16.3.5, each `(serves: <B/C ID>)` where known, with Window / Clean-hit % / Proactive flag | Per verdict |
| **E. Traits & working style** | Temperament, pace, review habits, how dissatisfaction shows, communication style | Slow |
| **F. Aversions & red lines** | What has annoyed or been forbidden, each with the incident + date | Per incident |
| **G. Model gaps** | Open questions the model cannot answer, each tied to the prediction it blocked; asked ONLY under §16.4's miss-triggered rules | As discovered |

### 16.10.2 Update discipline [MANDATORY]

- **Evidence or no entry** — C5 applied to psychology. Confidence ladder: 1 observation = Low; 2 consistent = Med; ≥3 consistent with no open contradiction = High (mirrors §16.4's ≥3 rule).
- **Contradiction → supersede**: replace the statement and keep a one-line supersession note (old view → new view + date). Never average two views into mush, never keep both silently.
- **Staleness**: section C is reviewed at every session start; A/B/E/F entries long uncited are re-confirmed opportunistically when adjacent evidence appears — never treated as eternal truths.
- **Update triggers**: every Miss (§16.4 channel 1 — mandatory); every calibration answer (mandatory); any explicit user self-statement ("I always prefer …" / "from now on always …") → record immediately with the quote; a **reflection pass every ~10 full-grade verdicts** — re-read recent ledger rows and distill what they jointly reveal (forward + backward reflection); compaction step ① (§16.3.4).
- **Reading cadence**: load the model at the start of every session where C16 runs — it IS the prediction context; the ledger is only opened for verdict bookkeeping.

### 16.10.3 Cold start & migration [HIGH PRIORITY]

- **Adopting this redesign with an already-filled ledger**: run a one-time distillation — read the ACTIVE ledger only (the archive stays unread; §16.3.4 still binds), extract candidate A–F entries with their evidence quotes, present them to the user for confirmation `[awaiting your OK]`, write the confirmed ones. The user's corrections during this review are themselves high-grade evidence — record them too.
- **Thin model (<5 entries)**: expect Low/Med confidence; multi-perspective (§16.1.1) is mandatory every turn; say honestly in the corridor line that the model is still cold — never fake certainty the model cannot support.

### 16.10.4 Privacy & lifecycle

- The model is **live personal data**: excluded from the §14.4 vault and from any distribution (same as the ledger and archive) — ship only the blank template.
- Durable backup path = the approval-gated memory sync of §16.5 (C15 bridge): the model survives machine/platform changes through the user's own memory system, not through the rule vault.
