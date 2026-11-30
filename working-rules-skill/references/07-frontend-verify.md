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

**What real-browser testing must include**: load the page and confirm rendering → inspect the Console for unexpected errors → genuinely click buttons, fill forms, submit → check the Network panel for the requests that the feature is expected to make and their contract/result → confirm the page gives correct feedback and state/persistence (list refreshes, toast appears, expected local state survives) → screenshot key steps and have the screenshots **visually inspected** against the expected layout/content. A saved screenshot is evidence to review, not proof by its existence. Cover relevant form boundaries, permission/failure feedback, refresh persistence, responsive layout, and keyboard/accessibility on critical paths; a clean Console alone cannot prove correct rendering or business behavior. For any UI built or changed this round, also check the §7.7 design floor (containers, full states, both themes, desktop/tablet/phone widths per §7.7.6) and §7.11 overlay visibility — open each popup near viewport edges and adjacent to tall cards and confirm it is fully visible and on top, not buried.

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

## 7.7 UI design standards — ship a designed interface, not a crude one [HIGH PRIORITY]

(Expanded 2026-11-30 on the user's instruction: the AI keeps shipping bare-text layouts, occluded popups, unstyled controls, and crude "it works" UIs with no design thought. A frontend must meet a design floor and carry real aesthetic judgment — "要做就做好，不要做特别简陋".)

**Color contrast [MANDATORY]**: color contrast must be respected; **flat single-color backgrounds that make content illegible are forbidden**. Build visual hierarchy through background-color differences, shadows, borders, and transparency.

**UX principles [SITUATIONAL]**: think from the user's perspective and keep the interface intuitive; care about interaction feel and create smooth, natural flows; **design around how humans use things, not around the underlying machine logic**.

**Design floor [MANDATORY]**: any user-facing frontend the AI builds or substantially changes must meet the baseline in §§7.7.1–7.7.7 before delivery. A working-but-crude UI — naked text dumps, unstyled controls, occluded overlays (§7.11), missing loading/empty/error states — is **not "done"**. Scale richness to the product tier (§17.0): a one-off internal script may stay plain, but anything with users gets the floor. This is **product quality, not AI commentary** — §7.10 still forbids tutorial/explanation/implementation text in the interface; designing well means better product surfaces, not more narrating text.

**The AI owns the aesthetic [HIGH PRIORITY]**: the checklist below is a floor, not a ceiling and not a substitute for taste. The AI is expected to **have and exercise its own aesthetic judgment** — coherence, rhythm, restraint, hierarchy, proportion — and to iterate visually in the built-in browser (§7.8) until the interface actually *looks* right, not merely functions. Reference good designs per §17.9 (quality products, established design systems, well-crafted open-source UI) and persist reusable design learnings to the project doc (§17.9 step 5). Do not decorate for decoration's sake; balance richness against §17.3 (no speculative complexity). Disclose notable design decisions in the C21 self-decided list.

**Implement the baseline as design tokens** (CSS variables / a theme object / a single style source), not scattered magic values — colors, spacing, radii, shadows, type sizes, z-index (§7.11) all come from one place (C19 / §17.10), so themes and adjustments are config changes, not code edits.

### 7.7.1 Visual foundation (the interface's visual base)

- **Color system**: primary / secondary / neutral scales; semantic status colors (success / warning / error / info); **light + dark theme token pairs**; color-blind-friendly distinction — never rely on hue alone, pair color with icon / shape / label.
- **Type system**: heading / body / caption size scale, weight rules, line-height and letter-spacing, CJK + Latin font pairing.
- **Icons & graphics**: one consistent style (line *or* filled, not mixed ad hoc), size-grid alignment, brand graphic rules.
- **Visual texture**: shadow elevation scale, gradient rules, glass / frosted effects where they fit, border and corner-radius tokens.

### 7.7.2 Layout & containers (the skeleton's order)

- **Grid**: consistent columns / margins / gutters and an alignment baseline.
- **Hierarchy**: size / color / weight signal content priority; core information is visually prominent.
- **Whitespace**: consistent padding / margin rhythm; breathing room between modules.
- **Proportion & balance**: deliberate visual proportions — consistent aspect ratios, aligned grid, balanced visual weight; the layout looks composed, not arbitrarily stretched (per-device proportion in §7.7.6).
- **Containers [MANDATORY]**: content lives in **cards / panels / sections** with background, border / radius, and elevation — **no naked text dumps placed directly on the page**. Group related content; separate unrelated content. Dialogs, drawers, and panels share the same container style language.
- **Dividers**: consistent weight and opacity.

### 7.7.3 Motion & micro-interactions (dynamic visual expression)

- **Control feedback**: button hover / press / focus states, ripple or equivalent press feedback, switch / checkbox transition, input focus animation.
- **Operation feedback**: tab / select transitions, dropdown open / close, tooltip fade in / out.
- **Page & module transitions**: fade / slide / scale between views; modal / drawer entrance direction + easing curve + backdrop fade; tab / step content cross-fade.
- **Scroll-linked**: sticky nav with background / shrink on scroll, parallax where it adds depth, custom scrollbar, smooth anchor scrolling.
- **Ambient**: skeleton shimmer, progress flow, loading spinners; staggered content entrance; optional particle / glow / data-viz effects where they fit the product.
- **Respect `prefers-reduced-motion`** and provide a motion-reduction path; animation must never block interaction or cause frame drops — degrade gracefully (§17.10). Motion is purposeful (feedback / orientation), not gratuitous; scale to tier.

### 7.7.4 Multi-sensory feedback (haptics + sound)

- **Consider sound feedback for interactive products**: lightweight click / tap sounds, success / error cues, confirmation sounds for important actions. Decide per product context and disclose (§17.9 / C21) — a quiet utility may legitimately skip sound, but the decision is **deliberate, not an oversight**.
- **Global toggle + persisted preference [MANDATORY when sound exists]**: a user-accessible master switch, respect system mute, **never autoplay sound on load, never force sound on the user**; conservative default volume.
- **Haptics on mobile where supported**: tap / long-press vibration, intensity scaled to operation importance; respect system haptic settings.
- Sound / haptic assets are lightweight, non-annoying, and consistent with the product's character.

### 7.7.5 Full-state coverage (every scene the interface can be in)

- **Loading**: first-screen skeleton, local spinners, lazy-image fade-in placeholders.
- **Empty**: no-data / no-results states with guidance (product copy per §7.10).
- **Result**: success / failure feedback; toast style + appearance rules (position, duration, stacking — see §7.11).
- **Exception**: offline, error, and permission-denied pages with recovery actions.
- **Control states**: default / hover / focus / disabled / selected / error all styled consistently.
- Every async surface has a loading path and an error path; no silent blank.

### 7.7.6 Multi-scenario & device adaptation (design it upfront, not as a retrofit)

(Strengthened 2026-11-30 on the user's instruction: browser UIs must auto-adapt across desktop / tablet / phone, with layout proportion, button size, and text size designed ahead of time. Merged into this existing subsection rather than a new chapter — `layout breakpoints` are already a configurable variation axis under §17.10, and §8's full-check already lists responsive layout.)

- **Device classes [MANDATORY for browser UIs]**: a browser-opened interface must adapt automatically across **desktop / tablet / phone**. Design the layout, buttons, and type for these classes *before* building (list them as variation axes per §17.10), not bolt on responsiveness afterward. Use media queries / container queries (or the framework's responsive system) so the same URL **auto-adapts and auto-switches** by viewport width and input method — no separate "mobile version" the user must hunt for or toggle manually.
- **Reflow, not just shrink**: on narrow screens restructure — stack columns, collapse nav into a drawer / menu, move secondary actions — rather than uniformly scaling everything down until it is unusable.
- **Layout quality & proportion**: balanced proportions and alignment at every supported breakpoint — consistent aspect ratios, grid alignment, and visual weight (the aesthetic clause, §7.7); no stretched / squashed controls, no orphaned whitespace, no overlapping or clipped regions.
- **Control & touch-target sizing**: size buttons / controls for their input method — **touch targets ≥ ~44×44 CSS px on touch devices** with adequate spacing between adjacent targets to prevent mis-taps (reference platform HIG: Apple 44pt / Material 48dp — adopt as design tokens per §17.9, adjust per product, not buried magic pixels per §17.10); pointer devices may use denser sizing. Button size relates to content and viewport, not arbitrary fixed pixels.
- **Text sizing**: a readable type scale per device (phone body text not below ~14–16px equivalent), hierarchy preserved across sizes, respect user font-scale; no text that requires zooming to read.
- **Orientation & safe areas**: handle portrait / landscape and mobile safe-area insets (notches, home indicator).
- **Theme**: light / dark auto + manual switching, high-contrast mode.
- **Cross-browser consistency**: normalize rendering and font differences.
- **Zoom / font-scale**: layout survives system font enlargement and browser zoom without clipping or overlap.
- **Verify across device widths** in the built-in browser (§7.8) using device emulation / responsive mode — desktop, tablet, phone — and inspect a screenshot at each; overlays (§7.11) must also fit and stay fully visible on the smallest supported screen.

### 7.7.7 Detail polish (humane visual details)

- Text-selection highlight color; long-press selection menu styling (mobile).
- Drag feedback: translucent ghost, drop-zone highlight.
- Overflow: ellipsis rules, long-content collapse / expand.
- Cursor semantics: pointer / text / grab / not-allowed per region.
- Rendering: image blur-up placeholders, anti-aliasing, animation frame-drop fallback.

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

## 7.11 Overlay, stacking & collision discipline — popups must never be buried [MANDATORY]

(Added 2026-11-30 on the user's instruction: popovers / dialogs / drawers / tooltips keep getting occluded by nearby cards because of stacking-context bugs or layout proximity, and small floating panels do not dodge the element covering them — e.g. a card on the right should make the popup flip to the left.)

**Trigger**: any floating / overlay surface — modal, dialog, drawer, popover, tooltip, dropdown, toast, context menu, date picker, command palette.

**Stacking discipline**:

1. **One documented z-index scale** (tokens, §7.7), not ad-hoc `9999`s. Overlay layers sit above content layers by construction.
2. **Render overlays through a portal** to the document body (or the app's overlay root) so they escape ancestor `overflow:hidden`, `transform`, `filter`, `opacity`, and stacking contexts that would clip or bury them.
3. **Modal behavior**: backdrop / scrim; clicking it and `Esc` close; focus is trapped inside and returned to the trigger on close; background scroll locked while open.
4. **Nested overlays** stack in opening order; the topmost is interactive; closing reveals the one beneath correctly.

**Collision-aware placement (auto-dodge) [MANDATORY for anchored floating panels]**:

- An anchored popover / tooltip / dropdown must measure available space and **flip / shift to stay fully visible** — if the preferred side is clipped by the viewport edge or covered by a sibling card, it moves to the opposite side (or shifts along the edge) automatically.
- Use a positioning engine with collision detection (e.g. Floating UI / Popper `flip` + `shift` + `size` middleware, or equivalent) rather than fixed absolute coordinates.
- Reposition on scroll / resize / content change; constrain max size to the viewport; never let a panel render half-off-screen or underneath an opaque sibling.

**Verify in the built-in browser (§7.8)**: open each overlay near viewport edges and adjacent to tall cards, and confirm it is fully visible and on top — screenshots inspected, not assumed. Test both themes (§7.7.6).

**Forbidden**: shipping an overlay that ordinary content can occlude; hardcoding popup coordinates without collision handling; letting a parent's `overflow:hidden` clip a dropdown; z-index arms races with magic numbers.
