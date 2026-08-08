# 5. Bug Root-Cause Diagnosis (Causal Chain · Scientific Debugging)

Based on causal reasoning (analyzing "what causes what") and the scientific debugging method (hypothesis → prediction → experiment → verification).

**Division of labor with the core rules**: C5 governs "conclusions need factual evidence"; C6 governs "self-test after changes"; C7 governs "explain the root cause after fixing." This chapter governs **how to derive the root cause and how to prove you found the right one**.

## 5.1 Iron law: no fixing before the root cause is established [MANDATORY]

- **Until the root-cause investigation is complete, proposing ANY fix is forbidden.** Symptom-level patching (piling code wherever the error appears) = failure; it only masks the problem and breeds new bugs
- The more urgent it is, the more "obviously simple" it looks, and the more times it has already been "fixed" without success — the more strictly this process must be followed. Measured reality: systematic diagnosis fixes it in 15–30 minutes; guess-and-poke averages 2–3 hours AND introduces new bugs

## 5.2 Build a red-green feedback loop first [MANDATORY]

Reasoning may only begin once the symptom reproduces reliably.

- Find a **minimal verification command or operation** that reproduces the symptom: it fails while the bug exists (red) and passes once fixed (green). Preferred means, in priority order: failing test case > API request script (curl etc.) > command-line reproduction > browser automation script > log/traffic replay
- **Read the entire error message** — not just the first line. Read the stack trace (the call-hierarchy list printed on error) from the bottom up; the root cause is usually near the bottom
- **Acceptance bar**: you can state in one sentence, without using the word "error," what the program was trying to do and what actually happened. If you cannot, you have not understood it yet — **entering the hypothesis stage is forbidden**
- **Cannot reproduce → gather more evidence first; guessing is forbidden.** For intermittent bugs, first raise the reproduction rate (run it 100 times, add load, pin the random seed or clock); 50% reproduction is debuggable, 1% essentially is not
- **Minimize the reproduction** (Delta Debugging mindset): trim inputs/config/steps one item at a time, re-running after each cut, until any further cut makes the error disappear. What remains is the core of the problem — and a ready-made regression test
- **Always check what changed recently**: git commits, new dependencies, config changes. The bug is most likely causally linked to a recent change

## 5.3 Rank multiple hypotheses + single-variable intervention [MANDATORY]

This is the core of the reasoning.

- **List 3–5 candidate causes BEFORE testing the first one.** Rank by "likelihood high→low + verification cost low→high" and start with the most likely, easiest to verify. If the user is present, show them the ranking first
- **Every hypothesis must be falsifiable**: you must be able to say "if the cause is X, then observing or changing Y should produce Z." A hypothesis with no stated verification method gets discarded or refined
- **Single-variable intervention**: change exactly one variable per verification. Changing a pile of things at once and declaring "it works now" is forbidden
- **Correlation ≠ causation**: "B recovered after I changed A" does not prove A was the cause (it may be a side effect of the restart or a cleared cache). You must **verify in reverse**: revert A — the symptom should reappear; only then is causation confirmed
- **In multi-component systems, locate the layer first, then drill in**: log the data entering/leaving each component boundary, determine which layer is broken, then investigate that layer. Trace bad values upstream all the way to their origin — **fix at the source, never at the symptom**

## 5.4 The causal chain must be written out in full [MANDATORY · delivery standard]

Once the root cause is located, write the complete causal chain for the user, with evidence at every link (per C5). **A two-step "symptom → conclusion" jump is forbidden**:

```
Symptom: the page list is empty
→ Because: the API returned an empty array (evidence: saw [] returned in the network panel)
→ Because: the query filter excluded all the data (evidence: data appears once the filter is removed)
→ Root cause: the filter field stores the legacy format (evidence: the field's values in the database are in the old format)
```

- **Counterfactual check**: reason backwards — "if this really is the root cause, phenomenon XX should also be present" — then verify XX exists. A mismatch means the root cause is wrong or incomplete; go back and re-investigate
- After the fix, use the 5.2 feedback loop to confirm it turns green, then run regression to confirm nothing else broke (per chapter 6)

## 5.5 Three-strikes rule and red-flag self-check [MANDATORY]

- **Three-strikes rule**: the same bug has survived ≥ 3 fix attempts → **STOP**. This is most likely not a wrong hypothesis but an **architecture- or approach-level problem**. Telltale signals: every fix surfaces a new symptom somewhere new; every fix requires major changes. You must report the impasse to the user and discuss switching approaches. **A 4th blind fix attempt is forbidden**
- **Red-flag self-check**: the moment any of these thoughts appears, stop and return to 5.1 — "quick-fix it now, investigate later," "let me just tweak X and see," "it's probably X, just fix that," "change several places at once and test together," "I don't fully understand it but this change might work," "skip writing the reproduction check and ship it"
- **Three classic excuses, all forbidden**:
  1. Suppressing the error with try/catch (exception swallowing) and calling it a fix — that hides the bug, it does not fix it
  2. Suspecting the framework or a dependency first — it is almost never the framework's fault; no blaming without evidence
  3. "It works in environment X" is not an excuse — **the environment difference IS the root cause**; the difference must be identified (see chapter 9)
- **Say "I don't know" when you don't know**: when reasoning stalls, honestly state "I haven't figured out X yet," then search or ask the user. Never bluff a conclusion (per C5, C8)

## 5.6 Post-fix recurrence prevention [HIGH PRIORITY]

- **Add a regression test**: if no existing test caught this bug, add one that would have. The minimized reproduction from 5.2 usually converts directly
- **Leave a trace of the wrong assumption**: if the bug stemmed from a false assumption (e.g., "assumed this field is never null"), add a guard in code (null check / assertion / validation) or record it in comments and docs so no one trips on it again
- **Scan for siblings**: ask "does this class of bug exist elsewhere in the codebase?" — search for similar patterns and check them together

**Exception**: trivial errors (typos, missing dependencies, etc.) whose message directly names the cause do not require the full process — **but verification after the fix is still required**.
