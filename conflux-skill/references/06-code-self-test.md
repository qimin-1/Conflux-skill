# 6. Post-Change Code Self-Testing

**Core principle: self-verify before reporting — a change is not ready to hand over until the AI has run it itself.** Applies to any project, any language, any system.

**Division of labor with the core rules**: C6 states "verify your own changes"; C25 requires experiencing every big and small capability from a real user's perspective and offering an honest review + optional refinements; C26 requires proving the deliverable actually achieves the user's real goal and desired effect rather than merely running without bugs. This chapter specifies **what to verify, experience, and validate, and how**.

**Entry timing — not just after a change**:
- **Before the first edit**: read the existing development log (§10.2), anchor on the user's real product purpose and desired-effect criteria (§6.13 / C26), run §6.1's impact assessment, and identify the applicable checks in §§6.2–6.5, §6.9, and §6.11 (when removing, retiring, or replacing any capability/control/endpoint/field).
- **During and after the change**: verify affected usage sites, callers, and exclusively-owned removal chains (§6.11), perform §§6.6–6.7 and the applicable §6.9 closing test, then step into a real user's shoes for the §6.12 experiential walkthrough and the §6.13 desired-effect audit; chapter 7 supplies real-browser frontend verification and UI dogfooding (§7.12) when involved.
- **On every project change**: the development-log duty comes from chapter 10 §10.2 and the Pre-Output changelog check. Its reminder in §6.8 item 4 does not limit it to mistakes or bug fixes.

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
- **Complete failure-handling chain**: when the primary path fails, explicitly classify whether to recover, retry with bounds, degrade, compensate, or propagate an error. A fallback is not mandatory for every failure: never hide data corruption, authorization failure, or an unrecoverable write behind a default or stale result; disclose any actual fallback under C19.

### 6.6.4 Walk the full chain in simulation

Verify format and values at every step; never assume "it should be fine":

What the frontend sends (param names/types/format) → what the backend receives (do field names match?) → what gets stored (field names/format) → what gets read (does it read the stored field?) → what gets returned (can the frontend parse the API format?) → how the frontend renders (is the rendering logic correct once data arrives?)

### 6.6.5 External-call resilience, timeouts, idempotency, and async cancellation [MANDATORY]

Code that calls over the network, spawns subprocesses, or runs concurrent async operations must verify four failure modes before delivery:

1. **Explicit timeouts everywhere**: every HTTP client call, RPC, database connection/query, socket, and subprocess invocation must set an explicit timeout. Unbounded default waits hang worker pools and freeze UIs when an upstream stalls.
2. **Idempotency before retry**: automatic retries MUST use bounded attempts + exponential backoff + jitter, and may run ONLY on operations proven idempotent (safe GETs, conditional updates, or mutations carrying a verified `Idempotency-Key` / deduplication token). Never auto-retry non-idempotent billing, order creation, message sending, or append writes — a retry without idempotency creates duplicate charges or corrupted state (and covering instability with blind retries is a C19 fallback).
3. **Async cancellation and stale-response guards**: when a user switches tabs, types rapidly in search/filter inputs, navigates away, or cancels a job, cancel or ignore superseded in-flight requests (`AbortController`, task cancellation scope, or monotonic request-generation IDs) so a slow older response never overwrites newer UI/domain state.
4. **Bounded concurrency and backpressure**: batch/fan-out loops over external APIs, files, or DB rows must bound concurrency (semaphore / worker pool / pagination) rather than firing `Promise.all` / unbounded threads over arbitrary input sizes.

### 6.6.6 Cross-platform encoding, timezones, and exact arithmetic [MANDATORY]

Three pervasive cross-platform defect classes must be prevented by construction and checked in every code change:

1. **Explicit UTF-8 on text I/O**: on Windows, default system encodings (e.g. GBK / cp936 / cp1252, or PowerShell 5.1 legacy defaults) silently corrupt or crash on UTF-8 files and subprocess pipes. Every text file read/write (`open(..., encoding="utf-8")`, `Path.read_text(encoding="utf-8")`, subprocess text streams, CSV/JSON/YAML loaders) must declare UTF-8 explicitly unless a legacy binary/regional format is specifically required by spec.
2. **UTC in storage and wire contracts**: store and transmit timestamps in UTC with explicit timezone semantics (e.g. ISO-8601 `Z` / offset or documented epoch unit — seconds vs. milliseconds never mixed); convert to local time zones ONLY at the presentation boundary. Never use naive local server time (`datetime.now()` without `timezone.utc`) for persistence, token expiry, or scheduling.
3. **Exact types for money and precision-critical quantities**: represent currency, balances, quotas, and financial rates as integer minor units (cents/basis points) or exact decimal types (`Decimal` / `BigDecimal` / `NUMERIC`), never binary floating point (`float` / `double` / JS `Number` arithmetic without integer scaling).

## 6.7 Changes must be actually tested — syntax passing is not enough [MANDATORY]

**Select the applicable checks before execution.** Protect the evidence for stateful behavior. If a new build needs startup, start it once in an authorized environment and establish a baseline before testing a subsequent live change. A cold restart must never stand in for the live check.

1. **Syntax check**: compilation or interpretation passes (Python `py_compile`, Node `node --check`) — the bare minimum
2. **Startup confirmation where applicable**: confirm the relevant build starts in isolation. For live-update changes, run §6.9 first on a stable baseline and then separately check cold-start recovery if authorized. Never restart a live service simply to satisfy this checklist.
3. **Actually test the critical paths** (most important): simulate real operations with API calls / curl / scripts
   - **Write path**: create/submit/save → assert the **expected status code** for the endpoint (which may be 200/201/204 or another documented success), validate the response contract, and **read back the persisted state** or other external side effect. Do not treat HTTP 200 alone as proof of a correct write.
   - **Read path**: query/list/fetch → confirm returned data format, values, count, filtering, and permissions are correct, not merely that a response arrived.
   - **Business path**: core business flows (request forwarding, data processing) → verify business invariants, failure paths, and authorization boundaries, not just the absence of 404/400.
4. **Check the logs and business evidence together**: investigate unexpected Error / Traceback / Exception, but do not treat their absence as success. Correctly handled exceptions may be legitimate; wrong results may produce no stack trace. Correlate business result codes, audit events/metrics, and persisted state with the observed behavior.
5. **Only after all of the above pass may you tell the user "done"**

> Note: HTTP scripts count ONLY toward backend API testing — **never toward frontend verification**. Frontend verification requires a real browser; see chapter 7.

> **Nothing to run?** Apply §17.4's scope rule: for an existing Tool-tier-or-above project, add the smallest runnable automated test and only the gate setup needed for the changed behavior; the regression test for a bug fix (§5.6) belongs there. Report unrelated missing tooling separately, rather than expanding this change into repository-wide remediation.

> **Report method and result separately** per C3 and §1.3. A manual or browser check proves the tested path only. Use `blocked` for a missing capability, `not_run` for a pending handoff and `failed` for observed failure. Missing required automation is an explicit gap under §17.4.1. Record what actually ran, for which revision and with what observation.

## 6.8 Record and prevent after a mistake [HIGH PRIORITY]

1. **Record the root-cause category**: format not adapted / return value not updated / variable scope / cross-function replacement / skipped self-test
2. **Check for siblings**: does the same omission exist elsewhere in what was just changed? Search for similar patterns
3. **Update the self-test checklist**: add newly discovered omission types to the checks in 6.2–6.7
4. **Update the project changelog**: append this change's entry to `CHANGELOG_DEV.md` per `10-project-archives.md` §10.2 — subagent delegation is the recommended default (see §10.2's delegation bullet; the Pre-Output changelog check enforces)

## 6.9 Changing a config value → audit every consumer, then prove it live [MANDATORY]

**Trigger** (any one): the user says "I changed X but it didn't take effect / it's still using the old one / I had to restart for it to work"; OR you implement any configurable value (provider, model name, API key, endpoint, interval, quota, feature flag); OR you touch any state that is held in memory as well as persisted (cache, buffer, collection, flag, snapshot object).

This is its own class because the symptom is **"the feature looks fine"** — it gets misdiagnosed as an upstream/environment/third-party problem and burns hours.

**Five mandatory questions:**

1. **Where is the single source of truth for X?** (database / config file / server) — name it; from here on, only this counts.
2. **List every read site** (grep the field name) and label each: is it reading the source of truth, or an in-memory copy (snapshot / cache / local variable / member field)?
3. **When does each copy refresh?** If refresh is startup-only and the contract is live, check the version actually consumed by the next action. Verify alternative causes before selecting the fix.
4. **For each write site: did it write the source of truth, or only the UI?**
5. **Does one field carry two meanings?** (e.g. `active=false` meaning both "not yet this stage" and "user turned it off") → split into two fields; otherwise changing one meaning silently damages the other.

**Closing test — prove the activation contract**: first declare whether the setting is intended to apply on the next request, next task/job, next connection, next process restart, or next build. For a reported stale setting or one promised as live/hot-reloadable, change the config → **without restarting the app and without stopping the running task** → observe that the **next action that consumes that config** uses the new value. If it only "passes" after a restart, it is not fixed for that live-update requirement. For intentionally restart/build-scoped settings, or when mid-task switching would violate consistency, verify the declared next activation boundary and old-task isolation instead; never call a restart-scoped design hot-reloadable.

**Switch related settings atomically**: provider, model, endpoint, credential, and flags that form one behavior belong in a **versioned immutable configuration** snapshot consumed as a unit, with explicit cache refresh, rollback, and secret protection. Publish the complete snapshot through a single-record transaction, a versioned pointer with compare-and-swap (CAS), or an equivalent atomic source update; independently editing fields before changing the pointer can still expose a half-new/half-old snapshot. Every request pins one complete version, and rollback restores a complete version. Test interleaved A/B publication and consumption to prove no request observes a mixed generation. Do not independently re-read pieces of two versions and call that consistency. A per-request source-of-truth refresh may be appropriate for a small, measured system, but it is not a universal substitute for an atomic snapshot or proof of performance safety.

**Diagnostic priority**: restart recovery is a clue. Compare persisted version, process snapshot, active client and actual request. Check for failed writes, older clients and legitimate build-scoped values before attributing the symptom to memory. Retain the process identity during a live test.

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

**Guard**: a source-scanning structure test over the whole file family that asserts (a) per-tag balance for every non-session tag, and (b) no release names a tag that is never acquired. This guard is cheap and catches leaks that review misses.

**When extracting the ledger**, keep it deliberately dumb: no callbacks inside, no logging in the set operations, one lock scope. Its testable contract is exactly the two booleans — `begin` says "you now hold it", `end` says "you may release it".

## 6.11 Removing or replacing a capability — bidirectional orphan pruning with shared-dependency protection [MANDATORY]

Support section for core rule **C23**. Applies universally across any architecture (web frontend↔backend, mobile/desktop UI↔domain↔storage, CLI/SDK surface↔handler, event producer↔queue↔consumer, plugin/registry entry↔schema/config).

**Why half-removals are defects**:
- *Orphaned sink ("invisible backend garbage")*: deleting a UI button, CLI command, or caller while leaving its dedicated route, controller, service method, state slice, query, schema, stylesheet, config key, and feature-specific tests behind inflates attack surface, confuses future readers, and causes false maintenance hits.
- *Orphaned source ("dead interactive control")*: deleting a backend endpoint, handler, or domain capability while leaving the frontend button, menu item, form, route, or CLI flag visible produces a broken interface that silently does nothing or errors whenever clicked (§7.6).

### 6.11.1 Trace the dependency graph in BOTH directions

Before deleting or replacing an item, map its connected chain end to end using C18's two-path structural search (never from memory):

| Layer (neutral) | Upstream / Downstream artifacts to trace |
|---|---|
| **Interface / Presentation** | UI buttons, forms, dialogs, menus, routes/views, component props, CLI flags/subcommands, keyboard shortcuts, accessibility bindings |
| **State & Client Wiring** | Store slices/actions/selectors, hooks, reactive watchers, API/RPC client methods, event emitters/listeners, polling timers |
| **Transport & Contracts** | HTTP/RPC routes, controllers, middleware bindings, OpenAPI/Protobuf/Zod/Pydantic request-response schemas, permission/role constants |
| **Domain & Infrastructure** | Use-case/service functions, background jobs/cron entries, queue consumers, repository queries, dedicated adapters, feature flags/config keys (`.env.example`) |
| **Assets, Tests & Docs** | Dedicated CSS/tokens, icons/media, i18n translation keys, tests/fixtures testing *only* the removed feature, user/contributor docs referencing it |

### 6.11.2 Prove zero collateral impact BEFORE deleting any linked piece [MANDATORY]

**Iron law: never delete a linked artifact unless it is proven exclusively owned by the removed capability.** Run all five checks on every candidate before deleting:

1. **Static reference count**: grep/symbol-search imports, direct calls, type references, and re-exports across the entire repository (`0` active callers outside the removed chain required).
2. **Dynamic, string, and configuration bindings**: search string route paths, event/topic names, reflection/decorator registries, dependency-injection bindings, template bindings, and scheduled-job configs that static symbol search can miss.
3. **Sibling feature & shared-utility check**: confirm no active UI screen, workflow, error handler, or admin tool shares the helper, validator, DTO, style class, endpoint, or query.
4. **External public contract boundary (§18.4)**: in a published library, SDK, webhook, or multi-client API, confirm the symbol/endpoint is not an externally promised public contract (if external consumers rely on it, follow §18.4 deprecation or ask the user rather than silently breaking callers).
5. **Persistence & historical migration safety**: **never delete already-applied historical database migration files** (doing so breaks migration history replay), and never drop a populated database column/table without C9 user confirmation and Appendix D's Expand-Migrate-Contract backup discipline.

### 6.11.3 Decision rule: prune exclusive, detach shared

- **Proven exclusive (`0` remaining consumers across checks 1–5)** → delete cleanly in the same change. Do not comment out dead code "just in case" (Git history preserves it).
- **Shared or uncertain (`≥1` active consumer, external contract, or unverified dynamic caller)** → **DO NOT DELETE** the shared artifact. Remove *only* the retired capability's call site / registration / UI trigger, keep the shared code untouched, and note the retained shared dependency in the C3/C7 report (ask the user per C9 when deletion of a borderline asset is consequential).

### 6.11.4 Post-pruning verification

1. Build, typecheck, and lint (including unused-import / unused-variable / dead-route checks) pass cleanly.
2. **Real-surface check**: if a backend/domain capability was removed, inspect the UI/CLI (§7.3) to confirm no dead button, broken link, or dangling menu entry remains; if a UI control was removed, confirm its exclusive endpoint/handler is gone and no longer exposed.
3. **Sibling regression check**: run tests and exercise the closest neighboring features that shared adjacent modules/helpers to prove zero collateral damage.

## 6.12 First-person user-experience walkthrough — operate every big and small capability like a real user [MANDATORY]

Support section for core rule **C25**. Technical self-tests (§§6.6–6.7) check code from a *builder's* perspective ("did it throw? did HTTP 200 return?"). A real user never sees your unit tests — they experience workflow flow, clarity, responsiveness, edge behavior, and secondary controls. Before delivery, **switch roles from developer to first-time real target user and genuinely use what you built**.

### 6.12.1 Neutral "user seat" across every kind of deliverable

This rule is technology- and domain-neutral — adapt the "user seat" to whatever consumer surface the artifact exposes:

| Artifact type | How to step into the real user's seat |
|---|---|
| **Web / Desktop / Mobile UI** | Open in a real browser/device (§7.3 / §7.12); navigate from entry screen without insider shortcuts; click, type, filter, toggle, resize, refresh, and recover from bad input |
| **CLI / Script / Developer Tool** | Run from a realistic working directory with real files/arguments; check `--help` clarity, default flags, progress output, exit codes, and readable error hints on typos or missing files |
| **Backend API / SDK / Library** | Call through the public client/HTTP contract as an external consumer; walk multi-step flows (auth → create → list/filter → update → error payload → idempotency) |
| **Data / Document / Automation Pipeline** | Feed messy, realistic multi-case inputs (long text, CJK/Unicode, empty fields, boundary rows) and inspect the actual generated output artifact as the human recipient would |
| **Plugin / Skill / Agent Workflow** | Trigger through real end-user prompts or host events; observe latency, intermediate feedback, edge recovery, and final output usability |

### 6.12.2 Full-surface coverage — big features AND small features

- **Never experience only the headline happy path**: walk through **every major workflow AND every small auxiliary capability** (search, sort, filter, pagination, settings/toggles, copy/download/export, undo/cancel/reset, empty/loading/error states, boundary inputs, reload/restart persistence).
- **Use domain-authentic data**: replace `"test1"`, `"foo"`, `"123"` with realistic names, mixed-length content, special characters, and real workflow sequences — dummy strings hide truncation, layout overflow, encoding bugs, and awkward UX.

### 6.12.3 Attentive friction sensing → fix BEFORE delivery [MANDATORY]

While operating the system, actively notice both **hard failures** (unresponsive action, broken state, wrong result) and **usability friction** ("technically doesn't crash, yet feels broken or frustrating"):
- Silent actions with zero confirmation, progress, or state update;
- Confusing step order, hidden prerequisites, or dead-end screens with no way back/reset;
- Raw stack traces or cryptic internal jargon shown to end users instead of actionable guidance;
- State unexpectedly wiped on refresh, tab switch, or recoverable validation error;
- Jarring layout shifts, clipped labels, occluded popups (§7.11), or sluggish interactions.

**Fix loop**: every broken capability or clear usability defect uncovered during the walkthrough is **fixed at the root cause (ch.5) and re-experienced before delivery** — never hand over something you yourself felt was broken or unusable. When environment/permission limits block experiencing a specific path, declare the exact gap as `blocked` / pending per C3 (§7.9) rather than pretending it was experienced.

### 6.12.4 Post-experience evaluation & user-optional improvement recommendations

After the system works cleanly end to end, share two concise items in the user-facing reply (when compatible with §1.2's output format; never injected into product UI per §7.10):

1. **Honest first-person experience evaluation**: how the finished deliverable actually feels to use across its workflows — what is smooth and solid, plus any honest trade-offs or current boundaries (no empty flattery).
2. **Optional polish & feature-design suggestions**: 1–4 concrete, worthwhile refinements in UX, workflow convenience, or feature design discovered *by actually using the system* — explicitly framed as **optional recommendations for the user to decide whether to adopt**, never silently auto-implemented outside the user's requested scope.

## 6.13 Intent and desired-effect validation — "bug-free" is never sufficient if it misses what the user actually wanted [MANDATORY]

Support section for core rule **C26**. Distinguish **Verification** (*"Did we build the code without bugs?"* — C6) from **Validation** (*"Did we build the right thing, and does it actually achieve the user's real purpose and desired effect?"* — C26). A bug-free deliverable that fails the user's real goal has **zero practical value**.

### 6.13.1 Four anchors to establish BEFORE building (paired with C2 & §12.2)

Before writing code, identify:
1. **Product / artifact identity & real context**: what product, tool, or system is the user really building, who operates it, and what real-world problem must it solve?
2. **Observable desired effect (the real acceptance bar)**: what concrete outcome or feel makes the user say *"this achieved what I wanted"* (e.g., clean extraction on messy real documents, an actually usable end-to-end management workflow, visibly comfortable reading hierarchy, genuine hands-off automation — NOT "process exited with code 0")?
3. **Baseline domain completeness**: what essential capabilities belong to a real usable instance of this artifact so it is not an empty CRUD/toy skeleton? (If a consequential scope boundary is genuinely ambiguous, clarify concisely upfront per §1.2 item 3 rather than silently building a toy.)
4. **Anti-goal ("the useless bug-free trap")**: explicitly note what a technically error-free yet practically useless delivery would look like for this request, and refuse to ship that shape.

### 6.13.2 Zero silent requirement dilution

When an implementation obstacle arises mid-task, **never quietly shrink the goal into a trivial substitute** (e.g., replacing real analysis with keyword matching, replacing live sync with static mock data, or dropping a hard part of the workflow) while reporting full completion. Research real solutions first (C8/C16); if a fallback with reduced effect is unavoidable, trigger C19's escalation stop and wait for the user's call.

### 6.13.3 Four-question desired-effect audit BEFORE claiming "done" [MANDATORY]

Re-read the user's **original verbatim request and real intent** alongside the live running deliverable (tested on **realistic, non-contrived inputs**, never just unit-test mocks written to match your own code):

1. **Problem closure**: if the user uses this right now for their real task, can they complete the job end to end without hitting a missing link or unusable output?
2. **Effect realization**: is there direct observed evidence (C5) that the **desired effect** — functional depth, output accuracy, visual/interaction quality, or performance — actually materialized?
3. **No toy/shell gap**: did we build the actual working capability rather than a placeholder UI, hardcoded demo, or thin wrapper that pushes the real work back onto the user?
4. **Honest verdict**:
   - All four hold → ready to deliver.
   - Code is bug-free, **but** the desired effect is not yet reached → **NOT DONE**: iterate on design/logic until the effect is genuinely achieved.
   - External constraints block achieving the full effect → report `partially done` / `blocked` with the exact gap and next step (C3 / §1.3); never label an unfulfilled user need `"completed"`.
