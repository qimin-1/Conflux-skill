# Framework Annotations

> The ONLY writable layer of the C16 v3 prediction system (protocol: `references/16-prediction.md` §16.3). The framework body `user-framework.md` is frozen; when reality diverges from it, one-line annotations land here.
>
> **Rules**:
> ① Trigger = observed deviation / stale fact / new evidence / missing node — evidence required (user quote or behavior + date), never speculation;
> ② Hit → write nothing (silence on success is the design);
> ③ Max **3 active annotations per node** — on overflow compress the oldest three into one summary line (keep key dates & quotes); the cumulative counter `[n×]` never decreases (compression does not reset it);
> ④ Counter semantics: `0×` = solid; `1–2×` = drifting (cite body + annotations together, weigh both); **`≥3×` = ⚠ contested** (cite only at low confidence; awaits owner-ordered re-distillation);
> ⑤ Annotations are **reference only, never an absolute standard** — they adjust citation weight, never silently override the framework body;
> ⑥ The AI writes here silently — no calibration questions, no verdict ritual, no other stats;
> ⑦ Personal data — never distribute, never commit.

## Health stats (increment-only)

```
Framework nodes total: 0
Annotated nodes: 0
Contested nodes (≥3×): 0
Annotations total: 0
Last annotation: (none)
```

## Node counters

| Node ID | n× | Status |
|---------|-----|--------|

## Annotations (append-only)

| Date | Node ID | Type (deviation/stale/new-evidence/missing-node) | Note + evidence |
|------|---------|--------------------------------------------------|-----------------|

## Re-distillation log

| Date | From version | To version | Trigger (owner order) | Annotations folded |
|------|--------------|------------|------------------------|--------------------|
| (none yet) | | | | |
