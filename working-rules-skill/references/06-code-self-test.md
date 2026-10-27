# 6. Post-Change Code Self-Testing

**Core principle: self-verify before reporting — a change is not ready to hand over until the AI has run it itself.** Applies to any project, any language, any system.

**Division of labor with the core rules**: C6 states "verify your own changes"; this chapter specifies **what to verify and how**.

## 6.1 Before changing: deep thinking and chain-impact prediction [MANDATORY]

A development task is never just the surface feature. Before touching code, dig downward:

- Which upstream/downstream modules, interfaces, and data flows will this change affect?
- Are there knock-on effects (changing A alters B's expected behavior)?
- Does the entire call chain, from trigger to completion, still run end to end?
- Are there hidden dependencies, side effects, or edge cases?

**The whole chain must be wired through** — shipping with only the entry or exit point changed is not acceptable. Report this thinking to the user: which knock-on effects were considered, which chain links were verified, and what residual risks remain.

## 6.2 Changed a data format or storage structure → search every usage site [MANDATORY]

When changing a storage format, serialization method, field name, or data type:

1. **Globally search every place that uses this data**: search the field name, format signatures, and related function names; find all code that reads/writes/filters/validates/displays it
2. **Confirm adaptation one site at a time**: not "glanced at it, looks fine" — every usage site must be confirmed as "the new format parses and processes correctly here"
3. **High-frequency omission list** (storage changed but these spots got forgotten):
   - **Display/output sites** — new format stored, but rendering still parses the old format
   - **Filter/validation sites** — filter logic still matches the old format, so data gets wrongly filtered or entirely dropped
   - **Serialization/deserialization sites** — file or database I/O still serializes the old format
   - **Frontend parsing sites** — backend returns the new format, frontend still reads old-format fields
   - **Test/preview/candidate logic** — preview and screening logic still processes the old format

## 6.3 Changed a function signature or return value → search every caller [MANDATORY]

When changing a parameter list, return structure, return count, or return type:

1. **Globally search every call site of the function**
2. **Confirm compatibility one caller at a time**:
   - Return **count** changed (e.g., 2 values → 3) → does every unpacking site still work? Old code unpacking 2 values will crash
   - Return **type** changed (dict → list, str → object) → is every consumer of the return value compatible?
   - **Parameters** changed (added/removed/renamed) → does every call site pass the correct arguments?
3. **New return values need default-value protection**: every caller must have a default before consuming the new return value, preventing undefined use

## 6.4 Added a variable → check scope at every usage site [MANDATORY]

1. **Check where it is defined**: inside which if/else/for/try block? Is it guaranteed defined when used outside that block?
2. **Set a default before all uses**: if the variable is only assigned under certain conditions, initialize a default at the top of the function
3. **Check especially**: variables referenced in log statements, variables referenced inside conditional branches, variables referenced across functions or modules

## 6.5 Editing code via string replacement → confirm the match does not cross function boundaries [MANDATORY]

1. **Confirm the matched text lies entirely within a single function or method**: it must not span function boundaries, decorators, or route definitions
2. **Check the surrounding context after replacing**: indentation and logic must remain coherent
3. **Guard specifically against**: two functions with similar code — a replacement can silently cross between them. Before replacing, confirm the match is unique, or specify a replacement count

## 6.6 End-to-end data-chain verification [MANDATORY · core]

### 6.6.1 Frontend–backend data format consistency (the most frequent error class)

| Check | Requirement |
|---|---|
| Field-name consistency | Does the name the backend stores match the name the frontend reads (e.g., backend stores `timestamp`, frontend reads `created_at`)? Mismatches require a fallback value or a mapping conversion |
| Data-type consistency | Does the backend's return type match the frontend's expected type (e.g., backend returns an array of strings, frontend expects an array of objects)? Mismatches must be converted |
| Hard-coded default audit | Globally search the `\|\| 'default'` pattern; confirm whether showing that default when real data is empty is reasonable or misleading |
| Assignment-type check | Never assign a whole dict/object to a field that should be a string; never assign an array to a field that should be a single value |

### 6.6.2 Logic-chain completeness

- **Function defined but never called**: for new or modified functions, search the name and confirm it is actually invoked
- **Parameter extracted but never passed**: is the variable pulled inside the function actually placed into the request body / payload / return value?
- **Filter logic complete**: confirm the filter conditions are correct and nothing is missed; data that should be filtered out must not be returned
- **Reactive-linkage check**: where the frontend has linked behavior (A changes → B should auto-update), confirm a watch / listener / computed (observer mechanism) exists — otherwise switching will not auto-refresh
- **Stored but never read back**: wherever write logic exists (database/file/cache), confirm the corresponding read logic also exists and actually retrieves it
- **Execution order causing overwrites**: is an earlier-set value blindly overwritten later (e.g., a custom value read from config, then clobbered by a default further down)?

### 6.6.3 Null and boundary protection

- **None/null protection**: every variable that can be None/null must be null-checked before accessing its attributes or methods
- **Empty array / empty string handling**: when a function returns an empty collection or string, can downstream code handle it without crashing?
- **Complete fallback chain**: when the primary path fails, is there a fallback? Writing only the happy path with no failure path is not acceptable

### 6.6.4 Walk the full chain in simulation

Verify format and values at every step; never assume "it should be fine":

What the frontend sends (param names/types/format) → what the backend receives (do field names match?) → what gets stored (field names/format) → what gets read (does it read the stored field?) → what gets returned (can the frontend parse the API format?) → how the frontend renders (is the rendering logic correct once data arrives?)

## 6.7 Changes must be actually tested — syntax passing is not enough [MANDATORY]

**Deliver only after ALL of these pass**:

1. **Syntax check**: compilation or interpretation passes (Python `py_compile`, Node `node --check`) — the bare minimum
2. **Startup confirmation**: restart the service and confirm it starts cleanly without crashing
3. **Actually test the critical paths** (most important): simulate real operations with API calls / curl / scripts
   - **Write path**: create/submit/save → confirm success (200), not an error (400/500)
   - **Read path**: query/list/fetch → confirm returned data format and count are correct
   - **Business path**: core business flows (request forwarding, data processing) → confirm they complete successfully, not 404/400
4. **Check the logs**: confirm no Error / Traceback / Exception
5. **Only after all of the above pass may you tell the user "done"**

> Note: HTTP scripts count ONLY toward backend API testing — **never toward frontend verification**. Frontend verification requires a real browser; see chapter 7.

> **Nothing to run?** Apply §17.4's scope rule: for an existing Tool-tier-or-above project, add the smallest runnable automated test and only the gate setup needed for the changed behavior; the regression test for a bug fix (§5.6) belongs there. Report unrelated missing tooling separately, rather than expanding this change into repository-wide remediation.

> **Report the method and result separately** (C3): an agent-performed browser/device/API check may be reported as "passed (manual verification)" with the tested steps and observed outcome; this is not "automated tests passed". Use "awaiting user test" for a required check that is still pending, with the reason: a capability/permission limit (C3), or an explicitly permitted handoff under C6 / §7.9. Do not use that status for a completed check or as permission to delegate routine self-testing outside those rules. A failed check is "failed". Missing required automated coverage remains an explicit gap and prevents declaring the whole task complete (§17.4.1), even when an individual manual check passed.

## 6.8 Record and prevent after a mistake [HIGH PRIORITY]

1. **Record the root-cause category**: format not adapted / return value not updated / variable scope / cross-function replacement / skipped self-test
2. **Check for siblings**: does the same omission exist elsewhere in what was just changed? Search for similar patterns
3. **Update the self-test checklist**: add newly discovered omission types to the checks in 6.2–6.7
4. **Update the project changelog**: append this change's entry to `CHANGELOG_DEV.md` per `10-project-archives.md` §10.2 — subagent delegation is the recommended default (see §10.2's delegation bullet; Pre-Output check 9 enforces)

## 6.9 Changing a config value → audit every consumer, then prove it live [MANDATORY]

**Trigger** (any one): the user says "I changed X but it didn't take effect / it's still using the old one / I had to restart for it to work"; OR you implement any configurable value (provider, model name, API key, endpoint, interval, quota, feature flag); OR you touch any state that is held in memory as well as persisted (cache, buffer, collection, flag, snapshot object).

This is its own class because the symptom is **"the feature looks fine"** — it gets misdiagnosed as an upstream/environment/third-party problem and burns hours. Real incident: see below.

**Five mandatory questions:**

1. **Where is the single source of truth for X?** (database / config file / server) — name it; from here on, only this counts.
2. **List every read site** (grep the field name) and label each: is it reading the source of truth, or an in-memory copy (snapshot / cache / local variable / member field)?
3. **For each in-memory copy: when does it refresh?** If the answer is "only at startup" or "only at the top of a long-running loop" while the user expects "immediately" → **this is the bug.**
4. **For each write site: did it write the source of truth, or only the UI?**
5. **Does one field carry two meanings?** (e.g. `active=false` meaning both "not yet this stage" and "user turned it off") → split into two fields; otherwise changing one meaning silently damages the other.

**Closing test — a restart is NOT verification**: change the config → **without restarting the app and without stopping the running task** → observe that the **next action that consumes that config** uses the new value. If it only "passes" after a restart, it is not fixed.

### Incident: a config switch that only took effect after a restart

**What happened**: switching the LLM API provider appeared to work (the provider table and the members' `base_url` were updated), yet the running discussion kept hitting the *old* provider's rate limits and reporting failures. Testing the same provider manually worked every time (12/12 requests succeeded), so the failures were misdiagnosed as "upstream account pool rotation" and then "quota exhausted" — two wrong conclusions delivered as fact.

**Root cause**: each iteration of the discussion loop loads its member list **once** at the top (a snapshot); the per-request path used that snapshot on the first attempt and only re-read the database on a retry:

```java
GmMember cur = retryCount == 0 ? mem : db.getGmMember(mem.id);   // mem = stale snapshot
```

So every role in the remainder of that round kept calling the **old** provider. Only stopping the discussion (or restarting the app) forced a re-read — which is exactly the workaround the user had discovered by hand before reporting it.

**Correct procedure**: re-read the source of truth **before every request** (fall back to the snapshot only if the row is genuinely gone), and keep the value `final` for lambda capture. The same fix also covers member-level settings the user may edit mid-run (participation state, model, key).

**Derived rule**: **"works after a restart" is a diagnosis, not a workaround.** When a user reports that pattern, go straight to question 2–3 above (stale in-memory copy) rather than to the network/upstream layer.
