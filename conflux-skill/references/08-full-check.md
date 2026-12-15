# 8. Comprehensive Check · 5 Dimensions

**Triggers**: the user says things like "comprehensive check," "full audit," "overall review," "check whether anything is wrong," "give it a health check," "see what else needs fixing."

**Does not trigger**: the user reports one specific issue (e.g., "the button doesn't respond") → just diagnose from the frontend per chapter 7.

**Adjacent scope**: questions about the project's *structure* or *collaborative readiness* rather than its *behavior* — "is the code well organized", "why is every change so painful", "can others co-develop this on GitHub" — are the §17.6 engineering gap audit + `18-collaboration-readiness.md` audit, not this chapter alone. When a comprehensive check runs on a Tool-tier-or-above project (§17.0), append the §17.6 engineering gap table (including a Collaboration Readiness C21 / ch.18 row) as a sixth section after Dimension 5 — a project that behaves correctly today but has no tests, no reproducible build, or solo-only edit hotspots is still unhealthy. If the system integrates LLMs, embeddings, RAG, or tool-calling agents, also evaluate `19-ai-app-engineering.md` safeguards inside Dimensions 2, 4, and 5.

**All five dimensions must be checked item by item — replying after checking only one is not acceptable.**

**Evidence and result states** (C3/C5 and §1.3): keep all five dimensions, including unavailable ones. Use `passed` only with an actual observation, `failed` for evidenced defects, `blocked` for unavailable capabilities, `not_run` for outstanding checks and `not_applicable` only when a dimension has no target. Identify method, revision and remaining gaps. Static inspection and runtime testing are distinct.

**Minimum evidence for high-risk claims**: record the check's input, method, location, and observed output. For N+1/index issues use query traces or plans, not a glance at ORM code; for transaction rollback use an observed failing operation and state comparison; for races/resource leaks use a targeted concurrency/repetition observation or equivalent dynamic evidence; for authorization/XSS use the relevant role/input and actual enforcement/output context. Static dataflow inspection and runtime behavior are separate results: the presence of a lock, transaction, validator, or escape call is not proof that it works. For CORS, test the real origin and deployed configuration, not just an arbitrary local port.

## 8.0 Large-project sharded inspection (`≥3` read-only subagents + doc-chapter alignment) [HIGH PRIORITY]

On a large or multi-module project, a single agent sweeping the entire tree in one context suffers from attention dilution and premature-completion bias ("thinks everything is done when substantial gaps remain"). When the host platform provides subagents (`C24` / `13-subagent.md` §13.10):

1. **Dispatch at least 3 fresh read-only subagents (`≥3`)**: never audit a large project with a single saturated context alone. Each subagent starts with clean focus on its assigned shard and evaluates all applicable checks in Dimensions 1–5 (plus §17.6 / ch.18 / ch.19 where relevant).
2. **Shard by document chapter ↔ code region, or by module boundary**:
   - **Documented project**: when requirements, specification, architecture, or feature docs exist, assign **one read-only subagent per document chapter/section paired with its corresponding code region** so every documented promise is verified line by line against actual code and runtime wiring.
   - **Undocumented or code-first project**: partition the codebase **by capability/module boundary** (§17.2), plus one cross-cutting integration shard where needed, so zero files fall between shards.
3. **Throttle to live concurrency capacity (`§13.10.2`)**: when sharding produces many units (e.g., 10–30+ chapters/modules), check platform subagent caps, model rate limits (`429` / RPM / TPM), and local machine load first. Run shards in **bounded rolling waves** (e.g., 3–5 concurrent read-only subagents per wave, stepping down on rate-limit or resource pressure) rather than bursting dozens simultaneously and failing.
4. **Main-AI synthesis & single-writer remediation (`§§13.10.3–13.10.4`)**: once all inspection shards return, the **main AI** cross-checks findings against primary evidence (C5), deduplicates, resolves cross-module conflicts, and produces the unified §8.6 report. If the user also authorized fixing defects in the integrated codebase, dispatch **at most ONE (`1`) active coding/fixing subagent at a time** under main-AI supervision — and if that subagent fails 3 times on a fix, the main AI takes over and fixes it directly. (If subagents are unavailable on the platform, perform the same chapter-by-chapter / module-by-module sharded passes sequentially in structured milestones per §12.5 and disclose the single-agent carrier.)

## 8.1 Dimension 1: Frontend

Keywords: UI rendering, event binding, state management, form validation, responsive layout, console errors, route navigation

- Does the UI render correctly (elements misplaced, missing, or styled wrong)?
- Are button events bound (does clicking trigger the corresponding handler)?
- Is state management correct (does data update properly after state changes — login state, cart count, form data)?
- Is form validation complete (required fields validated, format checks in place, error hints shown on failure)?
- Responsive layout (misalignment, overflow, or occlusion at different screen sizes)? Device-class adaptation, layout proportion, touch-target and text sizing per §7.7.6.
- Any console JS errors (red errors, yellow warnings in the Console panel)?
- Does route navigation work (correct URL after navigating, correct page content loaded, no blank screens)?

## 8.2 Dimension 2: Backend

Keywords: API response, parameter validation, exception handling, database queries, transaction rollback, concurrency safety, null pointer, resource leaks

- Do APIs respond normally (data returned, structure complete, response time reasonable)?
- Is parameter validation complete (required params checked; type/length/range limited; illegal params intercepted with error responses)?
- Any gaps in exception handling (classify exceptions, propagation boundaries, compensation/rollback, observability, and user feedback; broad try/catch coverage is not itself correctness and may hide faults)?
- Any database performance problems (N+1 queries — querying inside a loop; missing indexes causing slow queries; fetching everything without pagination)?
- Are transaction rollbacks correct (multiple DB operations wrapped in a transaction; rollback on failure)?
- Any concurrency-safety issues (locks around shared data touched by multiple threads/processes; race conditions)?
- Any null-pointer exceptions (null checks before use; empty query results handled)?
- Any resource leaks (database connections, file handles, network connections properly closed after use; paired acquire/release ledgers balanced per §6.10)?
- External-call resilience (§6.6.5): explicit timeouts on every outbound HTTP/DB/subprocess call, bounded backoff+jitter retries limited to idempotent/keyed operations, and bounded concurrency?

## 8.3 Dimension 3: Frontend–Backend Integration (the most critical)

Keywords: API path matching, HTTP method matching, parameter format matching, CORS, status-code handling, data-format parsing, auth token propagation

- **API path matching** (does the path the frontend calls exactly match the backend route — including case, slashes, prefixes)?
- **HTTP method matching** (frontend GET ↔ backend GET; frontend POST ↔ backend POST)?
- **Parameter format matching** (names consistent, types matching; can the backend parse the frontend's JSON; can it recognize the date format)?
- **CORS configuration** (are requests blocked by the browser's cross-origin policy; does backend CORS allow the frontend's domain; are allowed methods and headers complete)?
- **HTTP status-code handling** (does the frontend handle 200/400/401/403/404/500 distinctly, with user-friendly messages)?
- **Data-format parsing** (can the frontend parse the backend's JSON structure; are field names consistent; do nested structures match)?
- **Auth token propagation** (is the post-login token — the identity credential — stored according to the threat model rather than treating localStorage and Cookie as interchangeable? For cookies, verify **HttpOnly**, Secure, appropriate SameSite, expiry, and revocation where applicable; for browser-readable storage, assess XSS-driven credential theft. Is it attached to subsequent requests, validated by the backend, and handled on expiry without silently remaining authorized?)
- **Zero half-removed orphans** (`C23` / `§6.11` — are there orphaned UI buttons/controls pointing to retired backend endpoints, or dead unreferenced backend endpoints/handlers/schemas left behind after UI removals)?

## 8.4 Dimension 4: Bugs and Logic Issues

Keywords: boundary conditions, null handling, branch coverage, loop exit, race conditions, data consistency, logic loopholes

- **Boundary conditions** (how are null/zero/negative/empty-list/empty-string/huge inputs handled; can huge values overflow)?
- **Do branches cover all cases** (evaluate the business input domain, exhaustive types, and default behavior; not every `if` requires an `else`, and a switch's required cases depend on the language and contract)?
- **Are loop exit conditions correct** (possible infinite loops; exit conditions failing at boundaries)?
- **Race conditions** (data corruption when async operations run concurrently; timers properly cleared; superseded frontend/async requests cancelled or ignored via `AbortController` / generation IDs per §6.6.5)?
- **Data consistency** (inconsistency when multiple places modify the same data; frontend display in sync with backend truth; stale in-memory config snapshots checked per C17)?
- **Logic loopholes & cross-platform precision** (can business logic be bypassed — e.g., accessing login-required pages while logged out; monetary precision issues — integer minor units or `Decimal` rather than floating point; UTC storage + explicit timezone conversion per §6.6.6; explicit UTF-8 file/stream encoding on Windows/Linux)?

## 8.5 Dimension 5: Security

Keywords: SQL injection, XSS, privilege bypass, sensitive-data exposure, hard-coded secrets, missing input validation

- **SQL injection risk** (string-concatenated SQL; parameterized queries used; user input spliced directly into SQL)?
- **XSS (cross-site scripting)** (trace user-controlled sources to HTML/attribute/JavaScript/URL sinks; is encoding appropriate to each **output context**, with allowlist sanitization for rich text and safe DOM APIs instead of relying on generic "input escaping")?
- **Privilege-check bypass** (login-required APIs verifying the token; admin operations verifying the role; backend APIs behind frontend-hidden buttons also enforcing checks — **frontend hiding alone is never enough**)?
- **Sensitive-data exposure** (keys/passwords/tokens hard-coded; prefer a controlled **secret manager** or runtime injection and check that the decryption key is not exposed beside the ciphertext; encrypted config alone is not automatically safer. Do error messages leak internals such as stack traces)?
- **Input validation completeness** (length limits, type checks, format checks on all user input; duplicate-submission / idempotency protection)?
- **Dependency & supply-chain security** (§11.5 / §17.5.1 — dependency lockfile present, `npm audit` / `pip-audit` / `osv-scanner` or ecosystem equivalent checked for known high/critical vulnerabilities)?
- **AI / LLM boundary safety** (if applicable, per chapter 19 — indirect prompt-injection trust boundaries, structured output schema validation, cost/loop circuit breakers)?

## 8.6 Output Format

```
## Comprehensive Check Report
### Dimension 1: Frontend
- [pass/issue/not-run/not-applicable] Check item name: method + evidence/result + reason if not run/not applicable
(For issues, attach the specific problem description and the suggested fix; for unrun checks, state what would complete verification)
### Dimension 2: Backend
(same format)
### Dimension 3: Frontend–Backend Integration
(same format)
### Dimension 4: Bugs and Logic Issues
(same format)
### Dimension 5: Security
(same format)
### Engineering gaps (Tool-tier-or-above projects only — §17.6 gap table: Dimension | Current state (evidence) | Target | Priority | Effort)
### Summary
- X issues found in total
- Of which: X critical, X medium, X low
- Coverage: X passed / X issues / X not run / X not applicable (each with evidence or reason)
- Verification limits: static checks performed / runtime checks performed / unresolved checks
- Suggested fix priority: 1. XXX  2. XXX  3. XXX
```
