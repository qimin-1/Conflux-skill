# 8. Comprehensive Check · 5 Dimensions

**Triggers**: the user says things like "comprehensive check," "full audit," "overall review," "check whether anything is wrong," "give it a health check," "see what else needs fixing."

**Does not trigger**: the user reports one specific issue (e.g., "the button doesn't respond") → just diagnose from the frontend per chapter 7.

**Adjacent scope**: questions about the project's *structure* rather than its *behavior* — "is the code well organized", "why is every change so painful", "how is this project put together" — are the §17.6 gap audit (layering / modules / reuse / quality gates / configuration), not this chapter. When a comprehensive check runs on a Tool-tier-or-above project (§17.0), append the §17.6 gap table as a sixth section after Dimension 5 — a project that behaves correctly today but has no tests and no reproducible build is still unhealthy.

**All five dimensions must be checked item by item — replying after checking only one is not acceptable.**

## 8.1 Dimension 1: Frontend

Keywords: UI rendering, event binding, state management, form validation, responsive layout, console errors, route navigation

- Does the UI render correctly (elements misplaced, missing, or styled wrong)?
- Are button events bound (does clicking trigger the corresponding handler)?
- Is state management correct (does data update properly after state changes — login state, cart count, form data)?
- Is form validation complete (required fields validated, format checks in place, error hints shown on failure)?
- Responsive layout (misalignment, overflow, or occlusion at different screen sizes)?
- Any console JS errors (red errors, yellow warnings in the Console panel)?
- Does route navigation work (correct URL after navigating, correct page content loaded, no blank screens)?

## 8.2 Dimension 2: Backend

Keywords: API response, parameter validation, exception handling, database queries, transaction rollback, concurrency safety, null pointer, resource leaks

- Do APIs respond normally (data returned, structure complete, response time reasonable)?
- Is parameter validation complete (required params checked; type/length/range limited; illegal params intercepted with error responses)?
- Any gaps in exception handling (try-catch coverage, correct error responses after exceptions, uncaught exceptions crashing the service)?
- Any database performance problems (N+1 queries — querying inside a loop; missing indexes causing slow queries; fetching everything without pagination)?
- Are transaction rollbacks correct (multiple DB operations wrapped in a transaction; rollback on failure)?
- Any concurrency-safety issues (locks around shared data touched by multiple threads/processes; race conditions)?
- Any null-pointer exceptions (null checks before use; empty query results handled)?
- Any resource leaks (database connections, file handles, network connections properly closed after use)?

## 8.3 Dimension 3: Frontend–Backend Integration (the most critical)

Keywords: API path matching, HTTP method matching, parameter format matching, CORS, status-code handling, data-format parsing, auth token propagation

- **API path matching** (does the path the frontend calls exactly match the backend route — including case, slashes, prefixes)?
- **HTTP method matching** (frontend GET ↔ backend GET; frontend POST ↔ backend POST)?
- **Parameter format matching** (names consistent, types matching; can the backend parse the frontend's JSON; can it recognize the date format)?
- **CORS configuration** (are requests blocked by the browser's cross-origin policy; does backend CORS allow the frontend's domain; are allowed methods and headers complete)?
- **HTTP status-code handling** (does the frontend handle 200/400/401/403/404/500 distinctly, with user-friendly messages)?
- **Data-format parsing** (can the frontend parse the backend's JSON structure; are field names consistent; do nested structures match)?
- **Auth token propagation** (is the post-login token — the identity credential — stored properly in localStorage/cookie; attached to subsequent request headers; validated by the backend; and does the frontend redirect to login on expiry)?

## 8.4 Dimension 4: Bugs and Logic Issues

Keywords: boundary conditions, null handling, branch coverage, loop exit, race conditions, data consistency, logic loopholes

- **Boundary conditions** (how are null/zero/negative/empty-list/empty-string/huge inputs handled; can huge values overflow)?
- **Do branches cover all cases** (missing if-else branches; missing switch-case entries; default handled)?
- **Are loop exit conditions correct** (possible infinite loops; exit conditions failing at boundaries)?
- **Race conditions** (data corruption when async operations run concurrently; timers properly cleared)?
- **Data consistency** (inconsistency when multiple places modify the same data; frontend display in sync with backend truth)?
- **Logic loopholes** (can business logic be bypassed — e.g., accessing login-required pages while logged out; monetary precision issues — computing money in floating point; timezone issues in time arithmetic)?

## 8.5 Dimension 5: Security

Keywords: SQL injection, XSS, privilege bypass, sensitive-data exposure, hard-coded secrets, missing input validation

- **SQL injection risk** (string-concatenated SQL; parameterized queries used; user input spliced directly into SQL)?
- **XSS (cross-site scripting)** (user input rendered directly in the frontend — e.g., innerHTML; input escaping applied)?
- **Privilege-check bypass** (login-required APIs verifying the token; admin operations verifying the role; backend APIs behind frontend-hidden buttons also enforcing checks — **frontend hiding alone is never enough**)?
- **Sensitive-data exposure** (keys/passwords/tokens hard-coded; secrets in config files encrypted; error messages leaking internals — e.g., stack traces returned to users)?
- **Input validation completeness** (length limits, type checks, format checks on all user input; duplicate-submission protection)?

## 8.6 Output Format

```
## Comprehensive Check Report
### Dimension 1: Frontend
- [pass/issue] Check item name: explanation
(For issues, attach the specific problem description and the suggested fix)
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
- Suggested fix priority: 1. XXX  2. XXX  3. XXX
```
