# 6. Post-Change Code Self-Testing

**Core principle: self-verify before reporting — a change is not ready to hand over until the AI has run it itself.** Applies to any project, any language, any system.

**Division of labor with the core rules**: C6 states "verify your own changes"; this chapter specifies **what to verify and how**.

**Entry timing — not just after a change**:
- **Before the first edit**: read the existing development log (§10.2), run §6.1's impact assessment, and identify the applicable checks in §§6.2–6.5 and §6.9.
- **During and after the change**: verify affected usage sites and callers, then perform §§6.6–6.7 and the applicable §6.9 closing test; chapter 7 supplies frontend verification when involved.
- **On every project change**: the development-log duty comes from chapter 10 §10.2 and Pre-Output check 9. Its reminder in §6.8 item 4 does not limit it to mistakes or bug fixes.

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
3. **New return values need explicit contract handling**: every caller must deliberately handle the new shape, including absent, failure, empty, and permission-denied states where applicable. Use a default only when it is **meaningful and does not hide an error**; an explicit exception, validation failure, result type, or non-null contract is often safer than silently substituting a value.

## 6.4 Added a variable → check scope at every usage site [MANDATORY]

1. **Check where it is defined**: inside which if/else/for/try block? Is it guaranteed defined when used outside that block?
2. **Define a valid value or explicit failure before every use**: if the variable is only assigned under certain conditions, choose a semantically valid initialization, guard, assertion, or explicit error. A default is appropriate only when it is **meaningful and does not hide an error**; do not turn missing input, denied access, or failed computation into a plausible-looking value.
3. **Check especially**: variables referenced in log statements, variables referenced inside conditional branches, variables referenced across functions or modules

## 6.5 Editing code via string replacement → verify the intended editing scope [MANDATORY]

1. Prefer structured/semantic edits or precise symbol references where available. If text replacement is necessary, confirm the match identifies the intended entity and **intended editing scope**, not merely that it happens to lie within one function. A legitimate cross-function contract change may be intentional; an accidental single-function match may still hit the wrong string, comment, or local name.
2. **Check the surrounding context and complete diff after replacing**: indentation, semantics, affected callers, and neighboring definitions must remain coherent.
3. **Guard specifically against**: two functions with similar code — a replacement can silently cross between them or match only the easier-to-find twin. Before replacing, confirm identity and scope, use a deliberate replacement count when appropriate, then verify the changed behavior rather than treating uniqueness as correctness.

## 6.6 End-to-end data-chain verification [MANDATORY · core]

### 6.6.1 Frontend–backend data format consistency (the most frequent error class)

| Check | Requirement |
|---|---|
| Field-name consistency | Does the name the backend stores match the name the frontend reads (e.g., backend stores `timestamp`, frontend reads `created_at`)? Mismatches require a fallback value or a mapping conversion |
| Data-type consistency | Does the backend's return type match the frontend's expected type (e.g., backend returns an array of strings, frontend expects an array of objects)? Mismatches must be converted |
| Hard-coded default audit | Globally search the `\|\| 'default'` pattern; confirm whether showing that default when real data is empty is reasonable or misleading |
| Assignment-type check | Never assign a whole dict/object to a field that should be a string; never assign an array to a field that should be a single value |
| Single contract source (Tool tier+) | Prefer one shared schema/contract definition (OpenAPI, JSON Schema, Protobuf, Zod, Pydantic, or generated types) over maintaining two drifting hand-written field lists; validate payloads against that contract at the boundary |

### 6.6.2 Logic-chain completeness

- **Function defined but never called**: for new or modified functions, search the name and confirm it is actually invoked
- **Parameter extracted but never passed**: is the variable pulled inside the function actually placed into the request body / payload / return value?
- **Filter logic complete**: confirm the filter conditions are correct and nothing is missed; data that should be filtered out must not be returned
- **Reactive-linkage check**: where the frontend has linked behavior (A changes → B should auto-update), confirm a watch / listener / computed (observer mechanism) exists — otherwise switching will not auto-refresh
- **Stored but never read back**: wherever write logic exists (database/file/cache), confirm the corresponding read logic also exists and actually retrieves it
- **Execution order causing overwrites**: is an earlier-set value blindly overwritten later (e.g., a custom value read from config, then clobbered by a default further down)?

### 6.6.3 Null and boundary protection

- **None/null protection**: establish a non-null contract through types, construction, validation, assertions, or targeted checks before accessing attributes or methods. Not every variable needs a repeated null check; every nullable boundary does need deliberate handling.
- **Empty array / empty string handling**: when a function returns an empty collection or string, can downstream code handle it without crashing or changing business meaning?
- **Complete failure-handling chain**: when the primary path fails, explicitly classify whether to recover, retry with bounds, degrade, compensate, or propagate an error. A fallback is not mandatory for every failure: never hide data corruption, authorization failure, or an unrecoverable write behind a default or stale result; disclose any actual fallback under C21.

### 6.6.4 Walk the full chain in simulation

Verify format and values at every step; never assume "it should be fine":

What the frontend sends (param names/types/format) → what the backend receives (do field names match?) → what gets stored (field names/format) → what gets read (does it read the stored field?) → what gets returned (can the frontend parse the API format?) → how the frontend renders (is the rendering logic correct once data arrives?)

### 6.6.5 External-call resilience, timeouts, idempotency, and async cancellation [MANDATORY]

Code that calls over the network, spawns subprocesses, or runs concurrent async operations must verify four failure modes before delivery:

1. **Explicit timeouts everywhere**: every HTTP client call, RPC, database connection/query, socket, and subprocess invocation must set an explicit timeout. Unbounded default waits hang worker pools and freeze UIs when an upstream stalls.
2. **Idempotency before retry**: automatic retries MUST use bounded attempts + exponential backoff + jitter, and may run ONLY on operations proven idempotent (safe GETs, conditional updates, or mutations carrying a verified `Idempotency-Key` / deduplication token). Never auto-retry non-idempotent billing, order creation, message sending, or append writes — a retry without idempotency creates duplicate charges or corrupted state (and covering instability with blind retries is a C21 fallback).
3. **Async cancellation and stale-response guards**: when a user switches tabs, types rapidly in search/filter inputs, navigates away, or cancels a job, cancel or ignore superseded in-flight requests (`AbortController`, task cancellation scope, or monotonic request-generation IDs) so a slow older response never overwrites newer UI/domain state.
4. **Bounded concurrency and backpressure**: batch/fan-out loops over external APIs, files, or DB rows must bound concurrency (semaphore / worker pool / pagination) rather than firing `Promise.all` / unbounded threads over arbitrary input sizes.

### 6.6.6 Cross-platform encoding, timezones, and exact arithmetic [MANDATORY]

Three pervasive cross-platform defect classes must be prevented by construction and checked in every code change:

1. **Explicit UTF-8 on text I/O**: on Windows, default system encodings (e.g. GBK / cp936 / cp1252, or PowerShell 5.1 legacy defaults) silently corrupt or crash on UTF-8 files and subprocess pipes. Every text file read/write (`open(..., encoding="utf-8")`, `Path.read_text(encoding="utf-8")`, subprocess text streams, CSV/JSON/YAML loaders) must declare UTF-8 explicitly unless a legacy binary/regional format is specifically required by spec.
2. **UTC in storage and wire contracts**: store and transmit timestamps in UTC with explicit timezone semantics (e.g. ISO-8601 `Z` / offset or documented epoch unit — seconds vs. milliseconds never mixed); convert to local time zones ONLY at the presentation boundary. Never use naive local server time (`datetime.now()` without `timezone.utc`) for persistence, token expiry, or scheduling.
3. **Exact types for money and precision-critical quantities**: represent currency, balances, quotas, and financial rates as integer minor units (cents/basis points) or exact decimal types (`Decimal` / `BigDecimal` / `NUMERIC`), never binary floating point (`float` / `double` / JS `Number` arithmetic without integer scaling).

## 6.7 Changes must be actually tested — syntax passing is not enough [MANDATORY]

**Deliver only after ALL of these pass**:

1. **Syntax check**: compilation or interpretation passes (Python `py_compile`, Node `node --check`) — the bare minimum
2. **Startup confirmation**: restart the service and confirm it starts cleanly without crashing
3. **Actually test the critical paths** (most important): simulate real operations with API calls / curl / scripts
   - **Write path**: create/submit/save → assert the **expected status code** for the endpoint (which may be 200/201/204 or another documented success), validate the response contract, and **read back the persisted state** or other external side effect. Do not treat HTTP 200 alone as proof of a correct write.
   - **Read path**: query/list/fetch → confirm returned data format, values, count, filtering, and permissions are correct, not merely that a response arrived.
   - **Business path**: core business flows (request forwarding, data processing) → verify business invariants, failure paths, and authorization boundaries, not just the absence of 404/400.
4. **Check the logs and business evidence together**: investigate unexpected Error / Traceback / Exception, but do not treat their absence as success. Correctly handled exceptions may be legitimate; wrong results may produce no stack trace. Correlate business result codes, audit events/metrics, and persisted state with the observed behavior.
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

**Closing test — prove the activation contract**: first declare whether the setting is intended to apply on the next request, next task/job, next connection, next process restart, or next build. For a reported stale setting or one promised as live/hot-reloadable, change the config → **without restarting the app and without stopping the running task** → observe that the **next action that consumes that config** uses the new value. If it only "passes" after a restart, it is not fixed for that live-update requirement. For intentionally restart/build-scoped settings, or when mid-task switching would violate consistency, verify the declared next activation boundary and old-task isolation instead; never call a restart-scoped design hot-reloadable.

**Switch related settings atomically**: provider, model, endpoint, credential, and flags that form one behavior belong in a **versioned immutable configuration** snapshot consumed as a unit, with explicit cache refresh, rollback, and secret protection. Publish the complete snapshot through a single-record transaction, a versioned pointer with compare-and-swap (CAS), or an equivalent atomic source update; independently editing fields before changing the pointer can still expose a half-new/half-old snapshot. Every request pins one complete version, and rollback restores a complete version. Test interleaved A/B publication and consumption to prove no request observes a mixed generation. Do not independently re-read pieces of two versions and call that consistency. A per-request source-of-truth refresh may be appropriate for a small, measured system, but it is not a universal substitute for an atomic snapshot or proof of performance safety.

### Incident: a config switch that only took effect after a restart

**What happened**: switching the LLM API provider appeared to work (the provider table and the members' `base_url` were updated), yet the running discussion kept hitting the *old* provider's rate limits and reporting failures. Testing the same provider manually worked every time (12/12 requests succeeded), so the failures were misdiagnosed as "upstream account pool rotation" and then "quota exhausted" — two wrong conclusions delivered as fact.

**Root cause**: each iteration of the discussion loop loads its member list **once** at the top (a snapshot); the per-request path used that snapshot on the first attempt and only re-read the database on a retry:

```java
GmMember cur = retryCount == 0 ? mem : db.getGmMember(mem.id);   // mem = stale snapshot
```

So every role in the remainder of that round kept calling the **old** provider. Only stopping the discussion (or restarting the app) forced a re-read — which is exactly the workaround the user had discovered by hand before reporting it.

**Correct procedure for this incident's live-update contract**: publish a new complete configuration snapshot before the next request, and have every request consume one consistent snapshot (rather than mixing a cached member with newly read provider/key fields). In the original small system, re-reading the source of truth before every request was one possible implementation, with measured database cost and a fallback only if the row was genuinely gone; it is not a universal mandate for every application. Member-level settings edited mid-run (participation state, model, key) must switch under the same activation and rollback contract.

**Derived rule**: **"works after a restart" is a diagnosis, not a workaround.** When a user reports that pattern, go straight to question 2–3 above (stale in-memory copy) rather than to the network/upstream layer.

## 6.10 Paired acquire/release ledgers — every tag must release itself [MANDATORY]

**Trigger**: code keeps a "who is still busy" ledger — a set or counter of tags whose emptiness decides when a scarce resource is taken or released (wake lock, connection, file handle, stream subscription, spinner, transaction, in-flight counter).

**Why it is its own class**: a tag-keyed ledger fails **silently and asymmetrically**. Nothing throws, no test goes red, every call site looks locally correct, and the symptom appears only after that path runs once — as a resource that is never released.

**Iron law**: the tag passed to release must be the tag passed to acquire.
- `begin("order")` … `end("discuss")` removes nothing: `discuss` was never in the set, so `order` stays forever.
- An acquire with no release at all is the same leak, one step earlier.
- A release reachable only on the happy path (outside `finally` / `defer` / `with`) leaks on every error.

**Audit — cheap, and it catches what review misses**:
1. Grep for **both call names** (acquire and release), not for tags: tags are invented at the call site.
2. Build the per-tag tally. Every tag must have equal acquire/release counts, **except tags explicitly declared session-scoped**.
3. A session-scoped tag (acquired once for a long-lived session, released from several closing paths) must be named and justified in a comment — otherwise it is a leak wearing a name.
4. Confirm each release sits in an unconditional cleanup block.

**Guard**: a source-scanning structure test over the whole file family that asserts (a) per-tag balance for every non-session tag, and (b) no release names a tag that is never acquired. This guard pays for itself immediately — see the incident.

### Incident: seven mismatched tags, one wake lock held forever
A background-work ledger was a `Set<String>` driving a wake lock. The audit found six paths that acquired under their own tag (`order`, `repeat`, `takeover`, `vision`, `clarify`, `export`) but released under the session tag, plus one turn that acquired a tag and **never released it at all**. Because the set could never become empty, the wake lock was never released after any of those paths — a battery defect that unit tests, lint, and human review had all missed. Fix: extract the ledger into a tiny class (`begin` returns "was empty", `end` returns "is now empty"), make every path release its own tag, add the structure test. Note the guard found **six** of the seven; manual inspection of the obvious spots had found four.

**When extracting the ledger**, keep it deliberately dumb: no callbacks inside, no logging in the set operations, one lock scope. Its testable contract is exactly the two booleans — `begin` says "you now hold it", `end` says "you may release it".
