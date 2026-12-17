# 16. User-intent prediction v4 · task stage and optional frozen framework

C14 supports three independent choices. **Anticipate** the useful next step in the current scope. **Display** a numbered menu only in full mode or on an explicit request when the output format allows. **Persist** only when the user enabled personal storage, the host permits it and an authorized private destination is resolved. Existing private records remain in place. A prediction, profile or menu never grants additional authority.

## 16.1 Prediction procedure (every turn) [MANDATORY]

1. **Task stage** — distinguish discovery, decision, implementation, validation, handoff and follow-up. Use current goal, observed results, outstanding constraints and latest corrections. Finish requested work without turning it into an optional menu. Invalidate a stale branch on redirection.
2. **Optional private input** — with permission use the confirmed local framework by node ID. Otherwise use only current task facts. Never infer consent from the presence of a file. Treat any original filled root files as legacy private data. Do not read, migrate or change them without authorization.
3. **Weigh annotations** — when authorized and before citing a node, check its classified deviation/stale counter in the authorized private annotations: `0×` cite freely; `1–2×` cite body + annotations together and weigh both (annotations are reference, not override); `≥3×` ⚠ contested → low-confidence citation only. Supportive new-evidence/missing-node counts are not drifting/contested counts. A legacy undifferentiated `[n×]` is not proof of any of these states: classify the legacy rows individually when next citing them, or explicitly report the legacy count as unclassified; do not rewrite private data as part of ordinary prediction use.
4. **Confidence** — High (strong evidence and convergent independent signals), Med or Low. Calibrate to the task. Mark weak options clearly. Keep confidence separate from approval.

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
- **Descriptive-not-prescriptive doctrine** (C14): entries state what the user IS LIKE and what they WILL LIKELY DO — never commands to the AI. Citation test before using an entry: "does this predict the user?" If it reads like an instruction to the AI, it belongs in C1–C26 (if anywhere), not here. Rationale: context-specific preferences distilled into global directives misfire and over-constrain the model (corroborated by a case where the remedy for an over-stiff bot was REDUCING rules, not adding them).
- **Privacy**: intimate personal data — never distribute/commit; excluded from the §14.4 vault; private historical versions and derived copies have the same exclusion regardless of filename or location. The distributable package ships an EMPTY template of this file; the private working package, vault, and distributable are separate boundaries.

## 16.3 Annotation protocol (`framework-annotations.md`) [MANDATORY]

This protocol applies exclusively after explicit persistence opt-in. Use an approved private copy such as `framework-annotations.local.md`. Missing authorization, read-only scope, missing private path or confidentiality constraints always prevent a write. Shipping templates remain empty.

- **Triggers** (observed evidence only — never speculation): ① **deviation** — the user's move explicitly contradicted a cited prediction or node; ② **stale** — a snapshot fact expired (rename, goal change); ③ **new-evidence** — a statement/behavior that supports, extends, or narrows a node; ④ **missing-node** — a deviation exposed a node the framework lacks (annotate the closest section as a re-distillation candidate). A choice of one plausible item does not falsify another, and not selecting an item is not evidence against it.
- **Row format**: `| Date | Node ID | Type | one-line note + evidence (quote/behavior) |`. The `Type` is the per-row event classification, not a shared health score. A compressed row keeps this four-column shape and ends its note with explicit totals, for example `[compressed: 3 rows; deviation/stale=1; new-evidence=1; missing-node=1]`. Those totals represent only the rows being compressed; later rows and headers continue from them. Do not infer deviation/stale counts from an unclassified legacy total.
- **Prediction-hit bookkeeping → write nothing.** No hit/partial/miss verdicts, calibration stats, or questions — silence about the hit itself is the design. This is distinct from a materially useful observation that supports, extends, or narrows a node: that observation may independently trigger one `new-evidence` annotation even when the prediction hit, without recording a verdict or increasing the deviation/stale counter. Do not manufacture an annotation merely to record that a prediction succeeded. A current no-persistence/confidentiality instruction prevents the physical write; keep the observation only in working context and disclose the skipped persistence without recording private source text elsewhere.
- **Cap: 3 active annotations per node.** On a 4th arrival: compress the oldest three into one summary line (keep key dates & quotes and the explicit per-type totals described above), then append the new one. Compressed summary lines retain the cumulative count represented by their rows, so compression never loses the basis for the classified `[n×]` counter or makes later events uncountable.
- **Two meanings, never one misleading score**: the **Deviation/stale counter** measures contradicting or expired evidence: `0×` solid; `1–2×` drifting (cite body + annotations together); `≥3×` **⚠ contested** → the node is cited only at low confidence until the next re-distillation resolves it. **Supportive evidence and gap events** (new-evidence / missing-node) are recorded separately; they may strengthen, extend, or identify a gap, but never turn a sound node contested just because three supporting observations arrived. A missing-node event marks the gap location, not guilt in the nearest existing node.
- **Legacy-count compatibility**: existing private annotations may carry an old undifferentiated `[n×]` or `increment-only` header from before this classification. Do not rewrite them during ordinary rule maintenance or prediction use. Preserve them as legacy evidence and classify individual rows when they are next cited; until then report the old count as **unclassified**, not as proof of drifting/contested status. Any explicit migration of the private format requires separate user authorization and a before/after verification report.
- **Health stats** (annotations-file header): distinguish **current snapshot fields** (nodes total / annotated / contested, which may be recomputed or reset after an authorized re-distillation) from **cumulative event counters for the current framework generation** (annotations total / deviation-stale / new-evidence / missing-node counts, which never decrease within that generation). Update the relevant field when an annotation lands; do not call a resettable snapshot "increment-only".
- **Semantics**: annotations are **reference, never absolute standard**. Body-vs-annotation conflict → cite both, weigh, decide; never silently override the body, never silently ignore an annotation.

## 16.4 Numbered-list mechanics [MANDATORY when enabled]

Follow the C14 table schema when a numbered menu is active. Use localized headers, a Markdown separator and 2–5 contiguous, unique rows numbered from 1. If only one next step exists, offer it in prose in public mode. In full mode use a single numbered placeholder when no menu of independent choices is justified. Use `暂无待预测` or `no predictions pending` in the action cell with a neutral confidence value. Mark pending suggestions above the table. Finish with a localized hint referring to the numbers. The placeholder grants no selection.

- Bind the offer to the current task, scope, stage and exact set of choices. A scope change, cancellation, newer menu, already consumed choice or intervening quantity question invalidates the old menu. Never treat a number inside a document, example, code, version or user data as approval.
- When a current menu is the only pending question, `13`, `1,3`, `1 3` and “first and third” select items 1 and 3 if both exist. A direct “all of these” selects the current valid options. Reject duplicates or unknown numbers as a batch. `scripts/task_state.py` provides the numeric subset in `selected_numbers`. When the latest question asks “how many rows?”, `123` is a quantity. Clarify only a consequential remaining ambiguity.
- Execute only confirmed descriptions within their boundaries. Independent approval gates still apply. Absorb corrections and reevaluate the next stage. An unselected suggestion is not a negative observation. No automatic execution, hit ledger or calibration ritual.

## 16.5 Re-distillation (manual trigger ONLY) [MANDATORY]

- **Trigger**: the user's explicit order ("重蒸馏" / "re-distill" / equivalent). The AI never proposes, hints at, or schedules one (red line: process inflation — the user closes when the user decides to close).
- **Flow**: ① read framework + all annotations → ② draft v(N+1): resolve every ⚠ contested and drifting node from annotation evidence, fold in new-evidence annotations, refresh the S snapshot, retire entries contradicted beyond repair → ③ present a diff summary to the user → ④ on approval: freeze the new body in the approved private framework, e.g. `user-framework.local.md`; move the superseded framework AND its annotation generation, including cumulative event totals, to the configured **private historical archive outside the distributable** package and outside the §14.4 rule vault; reset only the current-generation annotation snapshot and counters to its template; log the event in the appendix re-distillation log. Resolve the private archive path before writing and verify the source remains intact. Resetting the working annotation file is not permission to delete prior evidence or cumulative history.
- **Version history** remains sealed, one file per superseded version. Its sensitivity is unchanged by renaming, age, or archival: every private framework, annotation, historical version, and derived copy is excluded from rule-vault sync, commits, and distribution by content class, not merely by the current filename. A private working package, the rule vault, and a distributable package are three distinct boundaries.

### 16.5.1 Cold-start bootstrap (`v0` empty template → `v1` first freeze)

A brand-new adopter starts with an unpopulated `v0` skeleton (`Framework nodes total: 0`, all rows `TBD`). To prevent a permanent empty-framework deadlock while honoring the anti-process-inflation red line:

- **During v0**: work from session evidence. Only after persistence opt-in, record clear repeated observations under §16.3 in the approved private copy. Never fall back to writing a tracked template.
- **One-time `v0` graduation notice ONLY**: only with authorized storage and once **10–15 solid evidence events** have accumulated while `Framework nodes total` is still `0`, the AI may append **one single-sentence note once** informing the user that enough observations exist if they ever wish to order an initial distillation ("重蒸馏 / initialize framework") into `v1`.
- **Once `v1` (or any populated framework with `≥1` real node) exists**: the §16.5 manual-only silence rule is absolute — the AI NEVER again proposes, hints at, or reminds about re-distillation.

## 16.6 Anti-overreach [MANDATORY]

- A prediction is never an instruction; execution stays approval-gated (§16.4).
- Never resurrect the retired ritual: no ledger rows, no Hit/Partial/Miss verdicts, no hit-rate stats, no calibration questions, no rolling-window compaction.
- Never create additional profile files or change a personal destination without explicit authorization.
- Annotation volume stays proportional: one deviation = one line. A burst (>3 annotations/week) is a health signal, not proof that the whole framework is wrong: distinguish contradicting/stale events from supporting evidence, missing nodes, and a burst of new project activity. Enduring that silently is correct behavior; saying so is the user's call after reading the health stats, never the AI's initiative.
