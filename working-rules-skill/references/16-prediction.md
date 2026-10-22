# 16. User-Intent Prediction from the Frozen Framework (v3)

> Support file for core rule C16. **v3 = framework redesign**: the frozen `user-framework.md` + capped `framework-annotations.md` replace the v2 ledger loop (per-turn rows, stats counters, verdict ritual, calibration questions, rolling archive). The v2 mechanics live sealed in `archive/16-prediction-v2.md` — historical reference only, consult exclusively during a user-ordered re-distillation or user audits. The old data files (`predictions-ledger.md`, `predictions-archive/`, `user-model.md`) were sealed and moved out of the package (2026-10-14); a distributable copy does not carry them — consult them only during a user-ordered re-distillation.

## 16.1 Prediction procedure (every turn) [MANDATORY]

1. **Causal chain** — current state → evidence-backed middle cause → predicted next action. A two-step "just done X → predicts Y" jump is forbidden; mirrors §5.4's ban on "symptom → conclusion".
2. **Cite framework nodes** — middle causes draw from `user-framework.md` entries by ID (S#/V#/P#/W#/T#/G#). A needed-but-missing node → predict from first principles; if a later deviation exposes the gap, annotate it `missing-node` as a re-distillation candidate. Never invent silent pseudo-entries.
3. **Weigh annotations** — before citing a node, check its counter in `framework-annotations.md`: `0×` cite freely; `1–2×` cite body + annotations together and weigh both (annotations are reference, not override); `≥3×` ⚠ contested → low-confidence citation only.
4. **Confidence** — High (High-confidence nodes + ≥2 convergent angles), Med, Low. Label honestly; Low items still get listed (C16).

### 16.1.1 Multi-perspective role-shift [MANDATORY when Med/Low or branches diverge]

Three angles: ① **role-reversal** — "as the user, given what just landed, what would I touch next?"; ② **neutral observer** — what would a bystander watching this workflow expect?; ③ **contrarian** — what move would surprise me? Convergent angles → confidence may rise; divergent → keep Med/Low and surface the branches in the numbered list. Every prediction combines this with the causal chain (methods-must-combine, C16).

## 16.2 Framework schema (`user-framework.md`)

**Frozen body** — distilled with the user's approval; the AI edits it ONLY during a user-ordered re-distillation (§16.5).

| Section | Contents | Volatility |
|---|---|---|
| **S** Identity & goal snapshot | who the user is; projects/goals as of the freeze date | goals stale fastest — drift corrected via annotations |
| **V** Values & decision drivers | what the user optimizes and trades off (descriptive facts) | slow |
| **P** Behavioral patterns | `WHEN <task type> AND <phase> AND <signal> → <predicted action>` + observation count | medium — patterns gain/lose via annotations |
| **W** AI historical misreads | miss anatomy: where and why the AI historically misjudged the user | slow (grows via annotations only) |
| **T** Traits, style & red lines | communication style, temperament, hard aversions with incident evidence | slow |
| **G** Known unknowns | what the framework knows it does not know | filled by user statements → annotations |
| **Appendix** | data sources, data-quality notes, health baseline at freeze, re-distillation log | frozen |

**Entry format**: `| ID | Entry (descriptive) | Evidence (verbatim quote/behavior + date) | Confidence | Notes |`

- **Confidence ladder**: 1 observation = Low, 2 consistent = Med, ≥3 non-contradicting = High. A user self-report PLUS a demonstrated live instance counts as 2. A contradicted entry is never edited in place — it gets an annotation (§16.3).
- **No horoscope-grade claims** — evidence or no entry, same discipline as v2 §16.10.
- **Descriptive-not-prescriptive doctrine** (C16): entries state what the user IS LIKE and what they WILL LIKELY DO — never commands to the AI. Citation test before using an entry: "does this predict the user?" If it reads like an instruction to the AI, it belongs in C1–C22 (if anywhere), not here. Rationale: context-specific preferences distilled into global directives misfire and over-constrain the model (corroborated by a case where the remedy for an over-stiff bot was REDUCING rules, not adding them).
- **Privacy**: intimate personal data — never distribute/commit; excluded from the §14.4 vault; the distributable package ships an EMPTY template of this file.

## 16.3 Annotation protocol (`framework-annotations.md`) [MANDATORY]

The sole writable layer between re-distillations.

- **Triggers** (observed evidence only — never speculation): ① **deviation** — the user's move contradicted a cited node; ② **stale** — a snapshot fact expired (rename, goal change); ③ **new-evidence** — a statement/behavior that extends or narrows a node; ④ **missing-node** — a deviation exposed a node the framework lacks (annotate the closest section as a re-distillation candidate).
- **Row format**: `| Date | Node ID | Type | one-line note + evidence (quote/behavior) |`
- **Hit → write nothing.** No verdicts, no stats, no questions — silence on success is the design.
- **Cap: 3 active annotations per node.** On a 4th arrival: compress the oldest three into one summary line (keep key dates & quotes), then append the new one. The cumulative counter `[n×]` never decreases — compression does not reset it; it measures lifetime node churn.
- **Counter semantics**: `0×` solid; `1–2×` drifting (cite body + annotations together); `≥3×` **⚠ contested** → the node is cited only at low confidence until the next re-distillation resolves it.
- **Health stats** (annotations-file header, increment-only): nodes total / annotated / contested / annotations total / last-annotation date — the only statistics v3 keeps; one-line update when an annotation lands.
- **Semantics**: annotations are **reference, never absolute standard**. Body-vs-annotation conflict → cite both, weigh, decide; never silently override the body, never silently ignore an annotation.

## 16.4 Numbered-list mechanics (2026-08-21 redesign; count range + numbering updated 2026-10-14)

Every turn, once the task is done: 3-column table (事项 | 置信度 | 内容), **2–5 items** — fit the count to how many genuinely plausible next steps exist, never fewer than 2, never more than 5 (adopting an earlier prompt lineage's range and replacing the old "2–3" cap; 2–3 stays the sweet spot, 4–5 only when the causal chain truly runs that long — otherwise take the top 3 and mention the rest in one plain sentence). **Rows are numbered with plain digits (1/2/3/4/5) in the 事项 column** — the digits ARE the reply handles. Whole list marked `[awaiting your OK]`, optionally one corridor-synthesis line prepended (hard cap 1 line). **End the list with the standing number-reply hint line** in the user's language, natural tone (adopting an earlier prompt lineage's convention; this reverses an earlier "no hint line" ruling); Chinese form, e.g.: 直接回复上面的数字编号，我就按对应项开始执行。 **Approval by digit string**: a concatenated reply like `123` = approve items 1+2+3 in one batch — no commas or spaces required; `1,3`, `1 3`, and word forms (e.g. "run the first and third") parse identically. Approved items are batch-executed in one go, never re-asked; unmentioned items are NOT approved. **Blanket approval** ("go with this" / "run them all") → execute every item in listed order; come back to confirm only on surprises. **Degenerate case** (adapted from an earlier lineage, which allowed a 1-item floor — reconciled with the user's min-2 rule): if nothing plausible comes to mind the list is still never skipped — a single item ("no predictions pending — just say the word") satisfies the never-skip guarantee; the 2-item floor applies whenever there IS material to predict. **Correction absorption**: the user rejects an item and restates it → absorb and adjust, never argue. **Never auto-execute at any confidence.** Off-menu moves are normal — the list is a reaction surface, not a task queue; an off-menu move that falsifies a cited node → annotation. The internal hit/deviation assessment drives ONLY the annotation decision — no ritual surfaces.

## 16.5 Re-distillation (manual trigger ONLY) [MANDATORY]

- **Trigger**: the user's explicit order ("重蒸馏" / "re-distill" / equivalent). The AI never proposes, hints at, or schedules one (red line: process inflation — the user closes when the user decides to close).
- **Flow**: ① read framework + all annotations (+ sealed v2 archives only if the user also authorizes mining them) → ② draft v(N+1): resolve every ⚠ contested and drifting node from annotation evidence, fold in new-evidence annotations, refresh the S snapshot, retire entries contradicted beyond repair → ③ present a diff summary to the user → ④ on approval: freeze the new body as `user-framework.md`; move the superseded version to sealed `archive/user-framework-vN.md`; reset the annotations file to its template; log the event in the appendix re-distillation log.
- **Version history** stays inside the package (sealed), one file per superseded version.

## 16.6 Anti-overreach [MANDATORY]

- A prediction is never an instruction; execution stays approval-gated (§16.4).
- Never resurrect the retired ritual: no ledger rows, no Hit/Partial/Miss verdicts, no hit-rate stats, no calibration questions, no rolling-window compaction.
- Never create additional personal-data files beyond `user-framework.md` + `framework-annotations.md` without a user order.
- Annotation volume stays proportional: one deviation = one line. A burst (>3 annotations/week) means the framework is substantially wrong — enduring that silently is correct behavior; saying so is the user's call after reading the health stats, never the AI's initiative.

## 16.7 Historical note

v1 (2026-08, ledger-only) → v2 (2026-09-09, ledger + user-model + write-only archive; "the ledger is the test bench, the model is the product") → **v3 (2026-10-13, frozen framework + capped annotations; per-turn recording retired)**. The v2 spec in full: `archive/16-prediction-v2.md`. Sealed data (kept outside the package, not carried by a distributable copy): the retired ledger, the rotated prediction archive, and the user model. All were distilled into `user-framework.md` v1, including a one-time full mining of the archive (overriding the old §16.3.4 write-only rule for that single pass).
