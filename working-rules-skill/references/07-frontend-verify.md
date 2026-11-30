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

**What real-browser testing must include**: load the page and confirm rendering → inspect the Console for unexpected errors → genuinely click buttons, fill forms, submit → check the Network panel for the requests that the feature is expected to make and their contract/result → confirm the page gives correct feedback and state/persistence (list refreshes, toast appears, expected local state survives) → screenshot key steps and have the screenshots **visually inspected** against the expected layout/content. A saved screenshot is evidence to review, not proof by its existence. Cover relevant form boundaries, permission/failure feedback, refresh persistence, responsive layout, and keyboard/accessibility on critical paths; a clean Console alone cannot prove correct rendering or business behavior.

**Tool priority**: platform built-in browser control (most direct, nothing to install) > Playwright / Puppeteer headless mode (suited to repeatable regression scripts). **Default to the built-in browser directly** — it is the first choice, not merely an equal option; reach for headless or a standalone browser only as a fallback when the built-in lacks a needed capability or the user asks. For routine interactive verification of an opened / existing project, use the built-in browser; do NOT install or launch Playwright / Puppeteer / standalone Chrome as the default. Headless frameworks earn their place as committed, repeatable regression suites (§17.4), not as the everyday interactive carrier. The built-in sidebar/preview browser counts as a real browser here; "real" refers to rendering + JS + interaction capability, not to being a standalone app, and using the built-in browser for the AI's own verification needs no user permission (see §7.8).

## 7.4 When capability is missing, silently giving up is forbidden [MANDATORY]

**Check the built-in browser first (§7.8).** Only if the platform has no built-in browser control, a headless browser cannot be installed, or the model cannot visually read screenshots — making real-browser testing impossible — **it is absolutely forbidden to mutter "can't do it" and abandon the whole testing path** (per C8). You must tell the user three things so they get a chance to help:

1. **What is missing**: the specific tool or capability (Playwright not installed, no browser-control permission, model cannot see images)
2. **Why it cannot be done**: environment limits / permission limits / model capability limits
3. **How the user can help**: run one install command (e.g., `npm install -D playwright`), enable a proxy, switch to a vision-capable model, manually grant a permission

Once the user resolves it, continue real-browser testing. Only if the user cannot resolve it for now do you downgrade to "frontend not actually tested; verification marked as awaiting user test" (per C3's three-level verification results). **Never claim untested things were tested.**

## 7.5 Multi-feature systems require full-feature self-testing before delivery [MANDATORY]

This prevents the user being dragged through dozens of tester rounds. After building or modifying a system with multiple feature points, you must personally click through **every feature** in a real browser before delivery — not just the one changed this time:

1. First list the feature inventory
2. Verify each by real operation; fix problems on the spot (root-cause per chapter 5), then re-test that feature + regression-test affected ones
3. Loop until the whole inventory passes, then deliver
4. On delivery, attach the inventory's verification results, each marked passed / awaiting user test (per C3), and use the **delivery matrix** below so manual coverage, automated coverage, current-change completion, and whole-project health are not collapsed into one claim.

**Delivering with part fixed and letting the user discover the rest = a violation.**

**Delivery matrix (shared with §6.7 and §17.4)**: report ① this change's implemented behavior, ② the feature inventory and personally exercised paths, ③ required automated tests and their actual results, ④ unrelated legacy gaps, and ⑤ pending/blocked checks. A full manual click-through proves only the scenarios actually exercised; it does not erase missing required automation. Conversely, passing automated tests do not replace real-browser verification. Whole-project health is not the same as this change being complete.

### Incident: the user was forced into dozens of rounds as tester (actually happened)

**What happened**: in a multi-feature system, only the feature changed that round was retested before
delivery; every other feature was left for the user to discover and report, over dozens of rounds.

**Why it happened**: the self-test was scoped to "what I touched" instead of "what the user can reach".

**Correct procedure**: before delivery, list the feature inventory and click through each one for real
(see §7.5). Delivery is only "done" when all of them pass — not when the changed one passes.

## 7.6 End-to-end wiring verification (anti-"fake feature") [MANDATORY]

It has repeatedly happened in practice that frontend buttons or panels were display-only, never actually wired to the backend — "like a PowerPoint" is the usual way this gets described. For every frontend button, form, and panel, first state its **declared effect**: backend mutation/query, local calculation, navigation, download, external integration, or pure UI state. Verify the complete chain appropriate to that effect; do not require an API call from a control that is intentionally local.

1. Activate the control → confirm its declared behavior actually starts, not merely a visual effect. For backend-backed controls, confirm the expected API request fires with the correct contract; for local calculation/navigation/download/UI state, assert the corresponding result directly.
2. For a backend-backed control, confirm the backend actually processes the request and that its status, business result, and side effects are correct.
3. For a data-producing action, confirm the frontend receives the expected data and renders it correctly; for a local action, confirm the expected state/artifact/navigation is actually produced.
4. Interaction closes the loop → confirm correct feedback and state after the action (list refreshes after submit, item disappears after delete, file downloads, local calculation is correct), including relevant failure and permission paths.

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

## 7.8 Choose the browser carrier neutrally — built-in and standalone are equally real [HIGH PRIORITY]

(Rewritten 2026-11-29 on the user's instruction: the old wording suppressed the agent's own built-in sidebar browser — both by treating it as a second-class "preview panel" and by gating its use on explicit user authorization — so the agent always reached for an external standalone browser such as Chrome. Modern agent IDEs ship a built-in browser in the sidebar; it is a first-class real browser, and using/opening it is the AI's own decision, not something to wait for permission on.)

**The criterion is capability, not built-in vs standalone.** A real browser (§7.3) is anything that truly renders the DOM, executes page JS, and supports real clicks/typing/automation. The agent's built-in sidebar/preview browser (Chromium-based, with automation and screenshots) satisfies this exactly as a standalone Chrome/Edge does. Neither is inherently more "real": do not prefer an external browser merely because it is external, and do not avoid the built-in one merely because it is built-in.

**For the AI's own verification (the default)**: use the platform's built-in browser control / automation first — it is already present, needs nothing installed, and renders for real (§7.3 tool priority). Using it to test is the AI's own verification carrier, **not** a user-facing window, so it does NOT require the user to ask for it. Fall back to headless Playwright/Puppeteer or a standalone browser only when the built-in lacks a needed capability (§7.4) or the user explicitly wants an external one.

**Opening or using the built-in browser is the AI's own situational decision — no explicit user authorization required.** (Changed 2026-11-29 on the user's instruction: the old "only if the user explicitly says so" / "user mentioned neither → open neither" gate is REMOVED.) The AI decides whether to open the built-in sidebar browser/panel — to run its own verification, or to show the user the result — based on whether it helps the task, not on waiting for permission. The built-in browser is the **direct default priority — use it first**; reach for a standalone desktop browser (via system command, e.g., `start http://localhost:5000` / PowerShell `Start-Process`) or headless only as a fallback when the built-in lacks a needed capability (§7.4) or the user prefers/asks for external. When the user does name a carrier ("open it in a browser" → standalone; "view it here / preview panel" → built-in), honor that wording as a preference, not as a gate. Keep the §7.9 / §10.5 tidiness discipline: do not leave leftover windows, tunnels, or background infrastructure behind.

## 7.9 Pick the cheapest verification carrier (user refinement, 2026-09-16)

Weigh the total cost of the whole loop — setup + test + cleanup + leftover risk — when deciding who verifies:

- **User verifies (one line)**: the result is visible at a glance or after one click (refresh → look), unambiguous to judge, and self-verification would require disproportionate setup (port forwards / tunnels / installs). Tell the user exactly: what to do + what to look for. Do NOT stand up tunnels or background infrastructure for a check the user can do in two seconds — leftover state is a real cost (the user has to remember to close it).
- **AI verifies (full self-test)**: the result is invisible to the eye, needs data-level or multi-step judgement, or the user cannot tell right from wrong by looking. Do the full real-browser verification here **using the built-in browser first (§7.8)** — this applies to testing an opened / existing project just as much as a newly built one. Install or launch third-party tooling (Playwright / Puppeteer / standalone Chrome) only if the built-in browser is genuinely unavailable or lacks the needed capability (per 7.4), never as the default.

The criterion is total time and simplicity for the WHOLE loop, not "who is responsible in principle". (Merged from a sibling fork where this refinement originated.)

## 7.10 UI content discipline — the interface shows the product, not the AI's commentary [MANDATORY]

(Added 2026-11-24 on the user's instruction: the AI keeps adding notes, tutorials, and explanations to the interface, especially right after implementing a feature. Stop.)

**Trigger**: building or changing ANY user-facing interface — web page, app screen, admin panel, dashboard, desktop UI, mini-program page.

**Forbidden unless the user explicitly asks for it**:

- Annotations or notes in the UI explaining how a feature works, that it was implemented, or what the AI changed ("此功能已实现…", "这里用了…技术", "新增：…")
- Tutorials, guides, walkthroughs, or "how to use this" text added on the AI's own initiative
- Explanatory banners, sections, cards, or tooltips whose purpose is to narrate the implementation rather than help operate the product
- Development commentary of any kind baked into the interface: changelog notes, "demo explanation" panels, technical footnotes, "implemented by AI" remarks

**Where explanations belong**: the reply to the user (C4's explanatory notes), README/docs, the chat archive — never silently baked into the interface. The user reads the explanation in the conversation; the interface stays clean.

**Boundary — what remains legitimate product copy**: functional labels, buttons, form-field hints, error messages, empty-state guidance, and onboarding that the user requested or the product spec requires. The test: **does this text help the user accomplish their task with the product, or does it narrate the AI's work?** The first is product content; the second is commentary and gets removed. When genuinely unsure, keep it minimal or ask — do not default to adding.

**After implementing a feature, add zero UI text about the implementation itself.** Deliver the working feature; describe it in the reply.

**Pre-delivery self-check**: scan every UI string added this change for commentary; remove it before delivery. If the user points out such clutter in an existing interface, remove it — do not defend it.
