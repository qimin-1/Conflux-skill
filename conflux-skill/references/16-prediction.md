# 16. User-Intent Prediction from the Frozen Framework (v3)

> Support file for core rule C14. **Framework design**: the frozen `user-framework.md` + capped `framework-annotations.md` are the only prediction assets; per-turn ledger bookkeeping is retired.

## 16.1 Prediction procedure (every turn) [MANDATORY]

1. **Causal chain** — current state → evidence-backed middle cause → predicted next action. A two-step "just done X → predicts Y" jump is forbidden; mirrors §5.4's ban on "symptom → conclusion".
2. **Cite framework nodes** — middle causes draw from `user-framework.local.md` (when present, git-safe private copy) or `user-framework.md` entries by ID (S#/V#/P#/W#/T#/G#). A needed-but-missing node → predict from first principles; if a later deviation exposes the gap (or during `v0` empty-template cold start, §16.5.1), annotate it `missing-node` / `new-evidence` in `framework-annotations.local.md` (or `framework-annotations.md`) as a distillation candidate. Never invent silent pseudo-entries.
3. **Weigh annotations** — before citing a node, check its classified deviation/stale counter in `framework-annotations.md`: `0×` cite freely; `1–2×` cite body + annotations together and weigh both (annotations are reference, not override); `≥3×` ⚠ contested → low-confidence citation only. Supportive new-evidence/missing-node counts are not drifting/contested counts. A legacy undifferentiated `[n×]` is not proof of any of these states: classify the legacy rows individually when next citing them, or explicitly report the legacy count as unclassified; do not rewrite private data as part of ordinary prediction use.
4. **Confidence** — High (High-confidence nodes + ≥2 convergent angles), Med, Low. Label honestly; Low items still get listed (C14).

### 16.1.1 Multi-perspective role-shift [MANDATORY when Med/Low or branches diverge]

Three angles: ① **role-reversal** — "as the user, given what just landed, what would I touch next?"; ② **neutral observer** — what would a bystander watching this workflow expect?; ③ **contrarian** — what move would surprise me? Convergent angles → confidence may rise; divergent → keep Med/Low and surface the branches in the numbered list. Every prediction combines this with the causal chain (methods-must-combine, C14).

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
- **No horoscope-grade claims** — evidence or no entry.
- **Descriptive-not-prescriptive doctrine** (C14): entries state what the user IS LIKE and what they WILL LIKELY DO — never commands to the AI. Citation test before using an entry: "does this predict the user?" If it reads like an instruction to the AI, it belongs in C1–C21 (if anywhere), not here. Rationale: context-specific preferences distilled into global directives misfire and over-constrain the model (corroborated by a case where the remedy for an over-stiff bot was REDUCING rules, not adding them).
- **Privacy**: intimate personal data — never distribute/commit; excluded from the §14.4 vault; private historical versions and derived copies have the same exclusion regardless of filename or location. The distributable package ships an EMPTY template of this file; the private working package, vault, and distributable are separate boundaries.

## 16.3 Annotation protocol (`framework-annotations.md`) [MANDATORY]

The sole writable layer between re-distillations.

- **Triggers** (observed evidence only — never speculation): ① **deviation** — the user's move explicitly contradicted a cited prediction or node; ② **stale** — a snapshot fact expired (rename, goal change); ③ **new-evidence** — a statement/behavior that supports, extends, or narrows a node; ④ **missing-node** — a deviation exposed a node the framework lacks (annotate the closest section as a re-distillation candidate). A choice of one plausible item does not falsify another, and not selecting an item is not evidence against it.
- **Row format**: `| Date | Node ID | Type | one-line note + evidence (quote/behavior) |`. The `Type` is the per-row event classification, not a shared health score. A compressed row keeps this four-column shape and ends its note with explicit totals, for example `[compressed: 3 rows; deviation/stale=1; new-evidence=1; missing-node=1]`. Those totals represent only the rows being compressed; later rows and headers continue from them. Do not infer deviation/stale counts from an unclassified legacy total.
- **Prediction-hit bookkeeping → write nothing.** No hit/partial/miss verdicts, calibration stats, or questions — silence about the hit itself is the design. This is distinct from a materially useful observation that supports, extends, or narrows a node: that observation may independently trigger one `new-evidence` annotation even when the prediction hit, without recording a verdict or increasing the deviation/stale counter. Do not manufacture an annotation merely to record that a prediction succeeded. A current no-persistence/confidentiality instruction prevents the physical write; keep the observation only in working context and disclose the skipped persistence without recording private source text elsewhere.
- **Cap: 3 active annotations per node.** On a 4th arrival: compress the oldest three into one summary line (keep key dates & quotes and the explicit per-type totals described above), then append the new one. Compressed summary lines retain the cumulative count represented by their rows, so compression never loses the basis for the classified `[n×]` counter or makes later events uncountable.
- **Two meanings, never one misleading score**: the **Deviation/stale counter** measures contradicting or expired evidence: `0×` solid; `1–2×` drifting (cite body + annotations together); `≥3×` **⚠ contested** → the node is cited only at low confidence until the next re-distillation resolves it. **Supportive evidence and gap events** (new-evidence / missing-node) are recorded separately; they may strengthen, extend, or identify a gap, but never turn a sound node contested just because three supporting observations arrived. A missing-node event marks the gap location, not guilt in the nearest existing node.
- **Legacy-count compatibility**: existing private annotations may carry an old undifferentiated `[n×]` or `increment-only` header from before this classification. Do not rewrite them during ordinary rule maintenance or prediction use. Preserve them as legacy evidence and classify individual rows when they are next cited; until then report the old count as **unclassified**, not as proof of drifting/contested status. Any explicit migration of the private format requires separate user authorization and a before/after verification report.
- **Health stats** (annotations-file header): distinguish **current snapshot fields** (nodes total / annotated / contested, which may be recomputed or reset after an authorized re-distillation) from **cumulative event counters for the current framework generation** (annotations total / deviation-stale / new-evidence / missing-node counts, which never decrease within that generation). Update the relevant field when an annotation lands; do not call a resettable snapshot "increment-only".
- **Semantics**: annotations are **reference, never absolute standard**. Body-vs-annotation conflict → cite both, weigh, decide; never silently override the body, never silently ignore an annotation.

## 16.4 Numbered-list mechanics [MANDATORY]

Every turn, once the task is done: render a 3-column table with headers localized to the reply language (`事项 | 置信度 | 内容` in Chinese; `Item | Confidence | Action` in English, etc.), normally **2–5 items** — fit the count to how many genuinely plausible next steps exist (2–3 stays the sweet spot, 4–5 only when the causal chain truly runs that long — otherwise take the top 3 and mention the rest in one plain sentence). **Rows are numbered with plain digits (1/2/3/4/5) in the first column** — the digits ARE the reply handles. Whole list marked `[awaiting your OK]`, optionally one corridor-synthesis line prepended (hard cap 1 line). **End the list with the standing number-reply hint line** in the user's language, natural tone (e.g. Chinese: `直接回复上面的数字编号，我就按对应项开始执行。`; English: `Reply with the item number(s) above and I will execute them directly.`). **Approval by digit string**: a concatenated reply like `123` = approve items 1+2+3 in one batch — no commas or spaces required; `1,3`, `1 3`, and word forms (e.g. "run the first and third") parse identically. Approved items are batch-executed in one go, never re-asked for their already-stated details; unmentioned items are NOT approved. **Blanket approval** ("go with this" / "run them all") → execute every item in listed order; come back to confirm on surprises and whenever a separately applicable dangerous-operation, privacy, publication, or irreversible-action rule requires it. Approval authorizes only the explicitly described work; it does not expand authority. **Degenerate case**: if nothing plausible comes to mind the list is still never skipped — a single item ("no predictions pending — just say the word") satisfies the never-skip guarantee; the 2-item floor applies whenever there IS material to predict. **Correction absorption**: the user rejects an item and restates it → absorb and adjust, never argue. **Never auto-execute at any confidence.** Off-menu moves are normal — the list is a reaction surface, not a task queue; an off-menu move that actually falsifies a cited node → annotation. The internal hit/deviation assessment drives ONLY the annotation decision — no ritual surfaces.

## 16.5 Re-distillation (manual trigger ONLY) [MANDATORY]

- **Trigger**: the user's explicit order ("重蒸馏" / "re-distill" / equivalent). The AI never proposes, hints at, or schedules one (red line: process inflation — the user closes when the user decides to close).
- **Flow**: ① read framework + all annotations → ② draft v(N+1): resolve every ⚠ contested and drifting node from annotation evidence, fold in new-evidence annotations, refresh the S snapshot, retire entries contradicted beyond repair → ③ present a diff summary to the user → ④ on approval: freeze the new body as `user-framework.md`; move the superseded framework AND its annotation generation, including cumulative event totals, to the configured **private historical archive outside the distributable** package and outside the §14.4 rule vault; reset only the current-generation annotation snapshot and counters to its template; log the event in the appendix re-distillation log. Resolve the private archive path before writing and verify the source remains intact. Resetting the working annotation file is not permission to delete prior evidence or cumulative history.
- **Version history** remains sealed, one file per superseded version. Its sensitivity is unchanged by renaming, age, or archival: every private framework, annotation, historical version, and derived copy is excluded from rule-vault sync, commits, and distribution by content class, not merely by the current filename. A private working package, the rule vault, and a distributable package are three distinct boundaries.

### 16.5.1 Cold-start bootstrap (`v0` empty template → `v1` first freeze)

A brand-new adopter starts with an unpopulated `v0` skeleton (`Framework nodes total: 0`, all rows `TBD`). To prevent a permanent empty-framework deadlock while honoring the anti-process-inflation red line:

- **During `v0`**: predict from task state + observed session evidence (first principles), and record clear, repeated user preferences/goals/patterns as `missing-node` / `new-evidence` rows in `framework-annotations.local.md` (or `framework-annotations.md`, subject to the 3-row per-section cap).
- **One-time `v0` graduation notice ONLY**: once at least **10–15 solid evidence events** have accumulated while `Framework nodes total` is still `0`, the AI may append **one single-sentence note once** informing the user that enough observations exist if they ever wish to order an initial distillation ("重蒸馏 / initialize framework") into `v1`.
- **Once `v1` (or any populated framework with `≥1` real node) exists**: the §16.5 manual-only silence rule is absolute — the AI NEVER again proposes, hints at, or reminds about re-distillation.

## 16.6 Anti-overreach [MANDATORY]

- A prediction is never an instruction; execution stays approval-gated (§16.4).
- Never resurrect the retired ritual: no ledger rows, no Hit/Partial/Miss verdicts, no hit-rate stats, no calibration questions, no rolling-window compaction.
- Never create additional personal-data files beyond `user-framework.md` + `framework-annotations.md` without a user order.
- Annotation volume stays proportional: one deviation = one line. A burst (>3 annotations/week) is a health signal, not proof that the whole framework is wrong: distinguish contradicting/stale events from supporting evidence, missing nodes, and a burst of new project activity. Enduring that silently is correct behavior; saying so is the user's call after reading the health stats, never the AI's initiative.
