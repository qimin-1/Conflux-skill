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

**What real-browser testing must include**: load the page and confirm rendering → inspect the Console for unexpected errors → genuinely click buttons, fill forms, submit → check the Network panel for the requests that the feature is expected to make and their contract/result → confirm the page gives correct feedback and state/persistence (list refreshes, toast appears, expected local state survives) → screenshot key steps and have the screenshots **visually inspected** against the expected layout/content. A saved screenshot is evidence to review, not proof by its existence. Cover relevant form boundaries, permission/failure feedback, refresh persistence, responsive layout, and keyboard/accessibility on critical paths; a clean Console alone cannot prove correct rendering or business behavior. For any UI built or changed this round, also check the §7.7 design floor (containers, full states, supported themes, relevant desktop/tablet/phone widths per §7.7.6) and §7.11 overlay visibility — open each popup near viewport edges and adjacent to tall cards and confirm it is fully visible and on top, not buried.

**Tool choice**: use whichever real-browser carrier fits the task and the environment — the platform's built-in browser control when it exists, or Playwright / Puppeteer headless for repeatable regression scripts. Choose by capability, availability, and the user's preference; do not prefer or avoid a carrier merely because it is built-in or external. Headless frameworks earn their place as committed, repeatable regression suites (§17.4). "Real" refers to rendering + JS + interaction capability, not to being a standalone application.

## 7.4 When capability is missing, silently giving up is forbidden [MANDATORY]

**Check the available browser carriers first (§7.8).** Only if the platform has no built-in browser control, a headless browser cannot be installed, or the model cannot visually read screenshots — making real-browser testing impossible — **it is absolutely forbidden to mutter "can't do it" and abandon the whole testing path** (per C8). You must tell the user three things so they get a chance to help:

1. **What is missing**: the specific tool or capability (Playwright not installed, no browser-control permission, model cannot see images)
2. **Why it cannot be done**: environment limits / permission limits / model capability limits
3. **How the user can help**: run one install command (e.g., `npm install -D playwright`), enable a proxy, switch to a vision-capable model, manually grant a permission

Resume the missing check when a carrier becomes available. Mark missing capability as `blocked`, an allowed pending handoff as `not_run`. Continue unaffected checks. Never claim untested things were tested.

## 7.5 Match browser coverage to delivery scope [MANDATORY]

For a new system, full acceptance or a broad high-risk change, exercise the full authorized feature inventory. For a focused change in an existing product, verify the changed behavior, dependent paths and critical smoke tests (§17.0). Expand coverage when evidence shows shared risk. No permission to mutate unrelated records or perform real purchases is implied.

1. List the in-scope features, critical states and dependencies. Identify any out-of-scope baseline failures.
2. Verify each by real operation. Fix failures introduced by the change within scope, re-test and run affected regressions. Record unrelated legacy defects separately.
3. Resolve relevant failures or mark blockers with observed evidence. Claim only the verified scope.
4. Use §1.3 statuses and the delivery matrix below. Keep manual coverage, automated coverage, change completion and project health distinct.

**A release claim requires the corresponding release checks.** A local fix need not silently become project-wide remediation.

**Delivery matrix (shared with §6.7 and §17.4)**: report ① this change's implemented behavior, ② the feature inventory and personally exercised paths, ③ required automated tests and their actual results, ④ unrelated legacy gaps, and ⑤ pending/blocked checks. A full manual click-through proves only the scenarios actually exercised; it does not erase missing required automation. Conversely, passing automated tests do not replace real-browser verification. Whole-project health is not the same as this change being complete.

## 7.6 End-to-end wiring verification (anti-"fake feature") [MANDATORY]

It has repeatedly happened in practice that frontend buttons or panels were display-only, never actually wired to the backend — "like a PowerPoint" is the usual way this gets described. For every frontend button, form, and panel, first state its **declared effect**: backend mutation/query, local calculation, navigation, download, external integration, or pure UI state. Verify the complete chain appropriate to that effect; do not require an API call from a control that is intentionally local.

1. Activate the control → confirm its declared behavior actually starts, not merely a visual effect. For backend-backed controls, confirm the expected API request fires with the correct contract; for local calculation/navigation/download/UI state, assert the corresponding result directly.
2. For a backend-backed control, confirm the backend actually processes the request and that its status, business result, and side effects are correct.
3. For a data-producing action, confirm the frontend receives the expected data and renders it correctly; for a local action, confirm the expected state/artifact/navigation is actually produced.
4. Interaction closes the loop → confirm correct feedback and state after the action (list refreshes after submit, item disappears after delete, file downloads, local calculation is correct), including relevant failure and permission paths.

**Pay special attention to polling and async features**: for async tasks like image or video generation, confirm the frontend is genuinely polling the status and genuinely updates the UI when polling reports completion.

**Symmetry on feature removal (C23 / §6.11)**: when a backend endpoint or capability is retired, remove or update every frontend button, menu item, form, and route that triggered it so no dead "click-does-nothing" control remains on screen; conversely, when a frontend control is removed, prune its exclusively-owned client wrapper, state slice, styles, and backend handler after proving zero shared consumers (§6.11.2).

## 7.7 UI design standards — ship a designed interface, not a crude one [HIGH PRIORITY]

> **Rationale**: prevents shipping bare-text layouts, occluded popups, unstyled controls, and crude "it works" prototypes with zero design craft. Any user-facing frontend must meet a clear design floor and exercise deliberate aesthetic judgment.

**Color contrast [MANDATORY]**: color contrast must be respected; **flat single-color backgrounds that make content illegible are forbidden**. Build visual hierarchy through background-color differences, shadows, borders, and transparency.

**UX principles [SITUATIONAL]**: think from the user's perspective and keep the interface intuitive; care about interaction feel and create smooth, natural flows; **design around how humans use things, not around the underlying machine logic**.

**Design floor [MANDATORY]**: any user-facing frontend the AI builds or substantially changes must meet the applicable baseline in §§7.7.1–7.7.7 before delivery. A working-but-crude UI — naked text dumps, unstyled controls, occluded overlays (§7.11), missing loading/empty/error states — is **not "done"**. Scale richness to the product tier (§17.0): a one-off internal script may stay plain, but anything with users gets the floor. This is **product quality, not AI commentary** — §7.10 still forbids tutorial/explanation/implementation text in the interface; designing well means better product surfaces, not more narrating text.

**The AI owns the aesthetic [HIGH PRIORITY]**: the checklist below is a floor, not a ceiling and not a substitute for taste. The AI is expected to **have and exercise its own aesthetic judgment** — coherence, rhythm, restraint, hierarchy, proportion — and to iterate visually in a real browser (§7.3/§7.8) until the interface actually *looks* right, not merely functions. Reference good designs per §17.9 (quality products, established design systems, well-crafted open-source UI) and persist reusable design learnings to the project doc (§17.9 step 5). Do not decorate for decoration's sake; balance richness against §17.3 (no speculative complexity). Disclose notable design decisions in the C19 self-decided list.

**Implement the baseline as design tokens** (CSS variables / a theme object / a single style source), not scattered magic values — colors, spacing, radii, shadows, type sizes, z-index (§7.11) all come from one place (C17 / §17.10), so themes and adjustments are config changes, not code edits.

### 7.7.1 Visual foundation (the interface's visual base)

- **Color system**: primary / secondary / neutral scales; semantic status colors (success / warning / error / info); **light + dark theme token pairs for products supporting both**; color-blind-friendly distinction — never rely on hue alone, pair color with icon / shape / label.
- **Type system**: heading / body / caption size scale, weight rules, line-height and letter-spacing, CJK + Latin font pairing.
- **Icons & graphics**: one consistent style (line *or* filled, not mixed ad hoc), size-grid alignment, brand graphic rules.
- **Visual texture**: shadow elevation scale, gradient rules, glass / frosted effects where they fit, border and corner-radius tokens.

### 7.7.2 Layout & containers (the skeleton's order)

- **Grid**: consistent columns / margins / gutters and an alignment baseline.
- **Hierarchy**: size / color / weight signal content priority; core information is visually prominent.
- **Whitespace**: consistent padding / margin rhythm; breathing room between modules.
- **Proportion & balance**: deliberate visual proportions — consistent aspect ratios, aligned grid, balanced visual weight; the layout looks composed, not arbitrarily stretched (per-device proportion in §7.7.6).
- **Grouping [MANDATORY]**: group related content and clearly separate unrelated content. Choose the medium deliberately: typography and whitespace for reading, aligned rows for dense data, sections or panels for tools, and cards where independent objects benefit from them. Match the existing design language. Verify the grouping visually at relevant widths.
- **Dividers**: consistent weight and opacity.

### 7.7.3 Motion & micro-interactions (dynamic visual expression)

- **Control feedback**: button hover / press / focus states, ripple or equivalent press feedback, switch / checkbox transition, input focus animation.
- **Operation feedback**: tab / select transitions, dropdown open / close, tooltip fade in / out.
- **Page & module transitions**: fade / slide / scale between views; modal / drawer entrance direction + easing curve + backdrop fade; tab / step content cross-fade.
- **Scroll-linked**: sticky nav with background / shrink on scroll, parallax where it adds depth, custom scrollbar, smooth anchor scrolling.
- **Ambient**: skeleton shimmer, progress flow, loading spinners; staggered content entrance; optional particle / glow / data-viz effects where they fit the product.
- **Respect `prefers-reduced-motion`** and provide a motion-reduction path; animation must never block interaction or cause frame drops — degrade gracefully (§17.10). Motion is purposeful (feedback / orientation), not gratuitous; scale to tier.

### 7.7.4 Multi-sensory feedback (haptics + sound)

- **Consider sound feedback for interactive products**: lightweight click / tap sounds, success / error cues, confirmation sounds for important actions. Decide per product context and disclose (§17.9 / C19) — a quiet utility may legitimately skip sound, but the decision is **deliberate, not an oversight**.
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

> **Rationale**: browser UIs must auto-adapt across desktop, tablet, and phone with layout proportion, button size, and typography designed upfront (`layout breakpoints` as a §17.10 variation axis; integrated with §8.1 responsive checks and §7.11 viewport-safe overlays).

- **Device classes [MANDATORY for browser UIs]**: a browser-opened interface must adapt automatically across **desktop / tablet / phone**. Design the layout, buttons, and type for these classes *before* building (list them as variation axes per §17.10), not bolt on responsiveness afterward. Use media queries / container queries (or the framework's responsive system) so the same URL **auto-adapts and auto-switches** by viewport width and input method — no separate "mobile version" the user must hunt for or toggle manually.
- **Reflow, not just shrink**: on narrow screens restructure — stack columns, collapse nav into a drawer / menu, move secondary actions — rather than uniformly scaling everything down until it is unusable.
- **Layout quality & proportion**: balanced proportions and alignment at every supported breakpoint — consistent aspect ratios, grid alignment, and visual weight (the aesthetic clause, §7.7); no stretched / squashed controls, no orphaned whitespace, no overlapping or clipped regions.
- **Control & touch-target sizing**: size buttons / controls for their input method — **touch targets ≥ ~44×44 CSS px on touch devices** with adequate spacing between adjacent targets to prevent mis-taps (reference platform HIG: Apple 44pt / Material 48dp — adopt as design tokens per §17.9, adjust per product, not buried magic pixels per §17.10); pointer devices may use denser sizing. Button size relates to content and viewport, not arbitrary fixed pixels.
- **Text sizing**: a readable type scale per device (phone body text not below ~14–16px equivalent), hierarchy preserved across sizes, respect user font-scale; no text that requires zooming to read.
- **Orientation & safe areas**: handle portrait / landscape and mobile safe-area insets (notches, home indicator).
- **Theme**: light / dark auto + manual switching, high-contrast mode.
- **Cross-browser consistency**: normalize rendering and font differences.
- **Zoom / font-scale**: layout survives system font enlargement and browser zoom without clipping or overlap.
- **Verify across device widths** in a real browser (§7.3) using device emulation / responsive mode — desktop, tablet, phone — and inspect a screenshot at each; overlays (§7.11) must also fit and stay fully visible on the smallest supported screen.

### 7.7.7 Detail polish (humane visual details)

- Text-selection highlight color; long-press selection menu styling (mobile).
- Drag feedback: translucent ghost, drop-zone highlight.
- Overflow: ellipsis rules, long-content collapse / expand.
- Cursor semantics: pointer / text / grab / not-allowed per region.
- Rendering: image blur-up placeholders, anti-aliasing, animation frame-drop fallback.

## 7.8 Choose the browser carrier by capability [HIGH PRIORITY]

> **Rationale**: modern agent IDEs may ship a Chromium-based built-in browser with full DOM rendering, JS execution, interaction, and screenshot support; other environments may only offer Playwright, Puppeteer, or a standalone browser. The carrier should follow capability and availability, not a built-in-versus-external label.

**The criterion is capability, not built-in vs. standalone.** A real browser (§7.3) is anything that truly renders the DOM, executes page JS, and supports real clicks/typing/automation. The agent's built-in sidebar/preview browser and a standalone Chrome/Edge are equally real. Do not prefer an external browser merely because it is external, and do not avoid the built-in one merely because it is built-in.

**Choose per environment and task**: use a built-in browser control when the platform provides one and it covers the needed verification; use headless or a standalone browser when the platform lacks a usable built-in control, when a repeatable scripted suite needs it, or when the user asks for that carrier. Either way, the AI may use its chosen carrier for its own verification without asking the user for permission. When the user names a carrier ("open it in a browser" → standalone; "view it here / preview panel" → built-in), honor that wording as a preference. Keep the §7.9 / §10.4 tidiness discipline: do not leave leftover windows, tunnels, or background infrastructure behind.

## 7.9 Pick the cheapest verification carrier [HIGH PRIORITY]

Weigh the total cost of the whole loop — setup + test + cleanup + leftover risk — when deciding who verifies:

- **User verifies (one line)**: only for a clear user preference or a genuinely unavailable or disproportionate setup and a result visible in one simple step. Use an available browser yourself first. State the exact action and expected result, keep it pending, and avoid unnecessary infrastructure.
- **AI verifies (full self-test)**: the result is invisible to the eye, needs data-level or multi-step judgement, or the user cannot tell right from wrong by looking. Do the full real-browser verification here **using a real browser available in this environment (§7.3)** — this applies to testing an opened / existing project just as much as a newly built one. Install or launch third-party tooling (Playwright / Puppeteer / standalone Chrome) only when no available carrier covers the needed verification (per 7.4), never as a reflexive default.

Keep routine self-verification with the agent. A handoff does not certify success.

## 7.10 UI content discipline — the interface shows the product, not the AI's commentary [MANDATORY]

> **Rationale**: interfaces are for end users operating the product, never a bulletin board for the AI to narrate what it implemented or how it works.

**Trigger**: building or changing ANY user-facing interface — web page, app screen, admin panel, dashboard, desktop UI, mini-program page.

**Forbidden unless the user explicitly asks for it**:

- Annotations or notes in the UI explaining how a feature works, that it was implemented, or what the AI changed ("此功能已实现…", "这里用了…技术", "新增：…")
- Tutorials, guides, walkthroughs, or "how to use this" text added on the AI's own initiative
- Explanatory banners, sections, cards, or tooltips whose purpose is to narrate the implementation rather than help operate the product
- Development commentary of any kind baked into the interface: changelog notes, "demo explanation" panels, technical footnotes, "implemented by AI" remarks

**Where explanations belong**: the reply to the user (C4's explanatory notes), README/docs or authorized project notes — never silently baked into the interface. The user reads the explanation in the conversation; the interface stays clean.

**Boundary — what remains legitimate product copy**: functional labels, buttons, form-field hints, error messages, empty-state guidance, and onboarding that the user requested or the product spec requires. The test: **does this text help the user accomplish their task with the product, or does it narrate the AI's work?** The first is product content; the second is commentary and gets removed. When genuinely unsure, keep it minimal or ask — do not default to adding.

**After implementing a feature, add zero UI text about the implementation itself.** Deliver the working feature; describe it in the reply.

**Pre-delivery self-check**: scan every UI string added this change for commentary; remove it before delivery. If the user points out such clutter in an existing interface, remove it — do not defend it.

## 7.11 Overlay, stacking & collision discipline — popups must never be buried [MANDATORY]

> **Rationale**: prevents popovers, dialogs, drawers, and tooltips from being clipped or occluded by sibling cards due to stacking-context traps or fixed coordinates without collision flipping.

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

**Verify in a real browser (§7.3)**: open each overlay near viewport edges and adjacent to tall cards, and confirm it is fully visible and on top — screenshots inspected, not assumed. Test both themes (§7.7.6).

**Forbidden**: shipping an overlay that ordinary content can occlude; hardcoding popup coordinates without collision handling; letting a parent's `overflow:hidden` clip a dropdown; z-index arms races with magic numbers.

## 7.12 Experiential UI dogfooding, desired-effect sign-off & optional UX suggestions (C25 + C26) [MANDATORY]

Mechanical click-testing (§7.5: "button clicked, API returned 200, no console error") is necessary but still misses how an interface *actually feels* and whether it *achieves the product effect the user wanted*. Before delivering any built or modified UI:

1. **Live inside the interface as a real first-time user (C25 / §6.12)**:
   - Start from the real entry page with realistic user content (long titles, CJK + Latin text, empty-to-populated transitions, rapid interactions — not `"test"` / `"123"`).
   - Experience **every major flow AND every small control** (secondary buttons, filters, search, modals/drawers, settings/theme/sound toggles, empty/error recovery, back/refresh persistence, desktop + narrow mobile viewports per §7.7.6).
   - Pay attention to real human feel: visual clarity, feedback immediacy, step smoothness, intuitive labeling, and whether anything feels clunky, confusing, dead-ended, or half-finished.
2. **Fix friction and broken details BEFORE delivery**:
   - Any unusable control, awkward interaction loop, missing feedback state, layout blemish, or broken edge case noticed during dogfooding is fixed and re-experienced in the browser before replying — never left for the user to stumble into.
3. **Validate product intent & desired visual/functional effect (C26 / §6.13)**:
   - Compare the live interface against what product/experience the user actually asked for: a bug-free page that looks or behaves like a bare skeleton, misses the core user workflow, or fails the intended visual/interactive effect is **not done** — refine it until the target effect is genuinely achieved.
4. **Report honest UX evaluation + user-optional suggestions (in the reply ONLY, never inside the UI)**:
   - Include a concise, candid assessment of the actual usage experience plus worthwhile UX/feature-design polish ideas for the user to consider adopting. Keep all commentary and suggestions strictly in the conversation reply — §7.10 forbids placing AI notes or explanations inside the product interface itself.
