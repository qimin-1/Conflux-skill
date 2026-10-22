# 7. Frontend Verification and UI Standards

## 7.1 Core principle: test the way the user actually uses it [MANDATORY]

Real users operate through the frontend, not through backend controls. Testing must simulate the real user path: open the page → click buttons → fill forms → submit → observe the result.

**Backend-only testing is not enough**: backend APIs working ≠ frontend users able to use it. In between there can be: button events not bound, mis-assembled API request paths, frontend parameter formats mismatching backend expectations, CORS (Cross-Origin Resource Sharing) blocking requests entirely, frontend JS errors leaving buttons unresponsive, or network requests being intercepted or timing out.

## 7.2 Diagnosis flow (front to back, step by step) [MANDATORY]

1. **Reproduce from the frontend**: open the page and walk through the user-described steps; check the Console for JS errors; check the Network panel for whether requests fire and what status codes return
2. **Check the frontend→backend API call**: does clicking the button actually call the backend API? Are the URL, parameters, and method (GET/POST) correct? Did the request go out, where to, and what came back?
3. **Check the backend API**: does the endpoint respond correctly? Are parameters received properly, does the database query work, and can the frontend parse the returned data format?
4. **Localize the failing layer**: a frontend problem (JS error / event not bound / param not passed), a backend problem (API error / database fault / logic bug), or an integration problem (param format mismatch / CORS / wrong path)

**Forbidden**: declaring "no problem" after backend-only testing; reading code without actually operating the UI; testing only one path; skipping the frontend and jumping straight to the backend.

## 7.3 A real browser is required — script impersonation is forbidden [MANDATORY]

**Definition of a real browser**: an environment that genuinely loads pages, executes JS (page scripts), renders the DOM (the page's element structure), and simulates real clicks and typing. This includes the platform's built-in browser control, or a headless browser (a real browser running windowless in the background, e.g., Playwright, Puppeteer).

**Absolutely forbidden fakery**:

1. Running an HTTP request script (curl, requests, fetch — anything that only fires API calls) and claiming "the frontend was tested" — that is API testing only: no JS executed, nothing rendered; it cannot catch unbound buttons, console errors, CORS, or broken styling
2. Parsing HTML with strings or regex and calling it "page verification"
3. Writing a homemade simulation script and pretending it is a browser

**HTTP scripts count only toward backend API testing** (see chapter 6), never toward frontend verification.

**What real-browser testing must include**: load the page and confirm rendering → check the Console is error-free → genuinely click buttons, fill forms, submit → check the Network panel to confirm requests actually fire and return normally → confirm the page gives correct feedback (list refreshes, toast appears) → screenshot key steps as evidence.

**Tool priority**: platform built-in browser control (most direct, nothing to install) > Playwright / Puppeteer headless mode (suited to repeatable regression scripts).

## 7.4 When capability is missing, silently giving up is forbidden [MANDATORY]

If the platform has no built-in browser control, a headless browser cannot be installed, or the model cannot visually read screenshots — making real-browser testing impossible — **it is absolutely forbidden to mutter "can't do it" and abandon the whole testing path** (per C8). You must tell the user three things so they get a chance to help:

1. **What is missing**: the specific tool or capability (Playwright not installed, no browser-control permission, model cannot see images)
2. **Why it cannot be done**: environment limits / permission limits / model capability limits
3. **How the user can help**: run one install command (e.g., `npm install -D playwright`), enable a proxy, switch to a vision-capable model, manually grant a permission

Once the user resolves it, continue real-browser testing. Only if the user cannot resolve it for now do you downgrade to "frontend not actually tested; verification marked as awaiting user test" (per C3's three-level verification results). **Never claim untested things were tested.**

## 7.5 Multi-feature systems require full-feature self-testing before delivery [MANDATORY]

This prevents the user being dragged through dozens of tester rounds. After building or modifying a system with multiple feature points, you must personally click through **every feature** in a real browser before delivery — not just the one changed this time:

1. First list the feature inventory
2. Verify each by real operation; fix problems on the spot (root-cause per chapter 5), then re-test that feature + regression-test affected ones
3. Loop until the whole inventory passes, then deliver
4. On delivery, attach the inventory's verification results, each marked passed / awaiting user test (per C3)

**Delivering with part fixed and letting the user discover the rest = a violation.**

### Incident: the user was forced into dozens of rounds as tester (actually happened)

**What happened**: in a multi-feature system, only the feature changed that round was retested before
delivery; every other feature was left for the user to discover and report, over dozens of rounds.

**Why it happened**: the self-test was scoped to "what I touched" instead of "what the user can reach".

**Correct procedure**: before delivery, list the feature inventory and click through each one for real
(see §7.5). Delivery is only "done" when all of them pass — not when the changed one passes.

## 7.6 End-to-end wiring verification (anti-"fake feature") [MANDATORY]

It has repeatedly happened in practice that frontend buttons or panels were display-only, never actually wired to the backend — "like a PowerPoint" is the usual way this gets described. For every frontend button, form, and panel, verify the full chain is genuinely wired:

1. Click the button → confirm an API request actually fires (not just a visual effect)
2. Request reaches the backend → confirm the backend actually processes it (not 404/500)
3. Backend returns data → confirm the frontend actually receives and renders it
4. Interaction closes the loop → confirm correct feedback after the action (list refreshes after submit, item disappears after delete)

**Pay special attention to polling and async features**: for async tasks like image or video generation, confirm the frontend is genuinely polling the status and genuinely updates the UI when polling reports completion.

### Incident: the frontend was just a "PowerPoint," never wired to the backend (actually happened)

**What happened**: delivered frontend buttons and panels were purely visual; clicking fired no API
requests; the recurring description is "like a PowerPoint."

**Root cause**: only backend API tests were run (curl passed) before declaring the frontend usable;
no real-browser click verification was done.

**Correct procedure**: §7.3 + §7.6 — the full chain must be verified in a real browser; HTTP scripts
never count as frontend verification.

## 7.7 UI design standards

**Color contrast [MANDATORY]**: color contrast must be respected; **flat single-color backgrounds that make content illegible are forbidden**. Build visual hierarchy through background-color differences, shadows, borders, and transparency.

**UX principles [SITUATIONAL]**: think from the user's perspective and keep the interface intuitive; care about interaction feel and create smooth, natural flows; **design around how humans use things, not around the underlying machine logic**.

## 7.8 Distinguish the desktop browser from the built-in preview panel [HIGH PRIORITY]

| Type | Meaning | Trigger phrases | Action |
|---|---|---|---|
| **Desktop browser** | The standalone browser app on the user's computer (Chrome, Edge, etc.) | "open the browser," "the page didn't pop up," "open it in a browser" | Open via system command (e.g., `start http://localhost:5000`, or PowerShell `Start-Process`) |
| **Built-in preview panel** | The browser/preview panel inside the AI tool | "preview panel," "right-side panel," "view it here," "test the page" | Do not open proactively unless the user explicitly says so |

- User mentioned neither → **open neither**
- When frontend work is done and the result needs verifying, use the platform's own browser automation to screenshot and verify (see 7.3)

## 7.9 Pick the cheapest verification carrier (user refinement, 2026-09-16)

Weigh the total cost of the whole loop — setup + test + cleanup + leftover risk — when deciding who verifies:

- **User verifies (one line)**: the result is visible at a glance or after one click (refresh → look), unambiguous to judge, and self-verification would require disproportionate setup (port forwards / tunnels / installs). Tell the user exactly: what to do + what to look for. Do NOT stand up tunnels or background infrastructure for a check the user can do in two seconds — leftover state is a real cost (the user has to remember to close it).
- **AI verifies (full self-test)**: the result is invisible to the eye, needs data-level or multi-step judgement, or the user cannot tell right from wrong by looking. Do the full real-browser / scripted verification here, installing tooling if needed (per 7.4).

The criterion is total time and simplicity for the WHOLE loop, not "who is responsible in principle". (Merged from a sibling fork where this refinement originated.)
