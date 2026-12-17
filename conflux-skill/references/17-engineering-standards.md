# 17. Engineering Standards (Layering · Modules · Reuse · Quality Gates · Project Configuration)

**Triggers**: creating a new project / app / service / tool; adding a feature or module to an existing codebase; any refactor or "clean this up"; the user asks about 工程规范 / 架构 / 模块化 / 代码结构 / 工程化 (engineering standards, architecture, modularity, code structure); taking over an existing codebase for the first time (→ §17.6).

**Not triggered by**: pure Q&A; config-value edits (→ C17); server operations (→ chapter 9); one-off scripts — these get only the Script tier of §17.0, nothing more.

**Division of labor with the other chapters**: chapter 6 verifies **a change**; chapter 8 checks **a running system's correctness**; chapter 11 picks **what technology** to use; chapter 10 keeps the project's **records** (`CHANGELOG_DEV.md` / `DEPLOY_STATUS.md`). This chapter governs **the shape of the codebase itself** — how it is layered, split, de-duplicated, self-verified, and reproduced — so that it stays changeable after delivery. C6 says "run build/tests/lint"; this chapter says **the project must HAVE them**.

**Why this chapter exists**: a delivered project passed acceptance feature-by-feature yet arrived structurally unmaintainable — no separation of concerns, business logic tangled with UI and data access, no tests and no CI so every change had to be verified by hand, and a build that could not be reproduced from a fresh clone. Every feature worked; the codebase could still not be changed safely. The rule set had 21 core rules about *how the AI works* and zero about *what the AI's output must be shaped like*. This chapter closes that gap.

## 17.0 Scale the standard to the project — the tier gate [MANDATORY]

Classify the project **before** applying anything below; state the tier in the reply (one phrase). Over-engineering a throwaway script is as much a violation as under-engineering a product (red line: process inflation — fewer rules feel more natural, not more).

| Tier | What it is | What this chapter requires |
|---|---|---|
| **Script** | One file (or two), run by the author only, no persistent state beyond its own output, not iterated across sessions | Only: dependencies + runtime version noted in a header comment; a one-line "how to run" at the top. Nothing else from this chapter |
| **Tool / Prototype** | Multi-file; iterated across sessions; runs locally for the author; no outside users yet | §17.1–§17.3 in full; §17.4 without CI (tests on core logic + lint/format, one command); §17.5 in full except CI/versioning; structural collaboration seams per `18-collaboration-readiness.md` §§18.1–18.4 so opening up later never requires a rewrite |
| **Product / Service** | Has users other than the author, OR runs on a server / phone / is distributed / open-sourced / co-developed / sold | Everything: §17.1–§17.5 including CI, versioning, fresh-clone test, full collaboration & fork-safe workflow (`18-collaboration-readiness.md` §§18.1–18.5), and the §17.7 engineering-state line in every delivery report |

**Scope of §§17.4–17.5**: within the project's tier, new projects and explicitly authorized whole-project remediation apply these requirements to the whole project. For a focused change in an existing project, "every module / entry point" means the new or changed behavior plus affected integration paths; new test, lint, CI, and configuration setup is limited to what that verification needs. Run existing gates; record unrelated legacy gaps without widening the task. Unchanged modules do not acquire new test or tooling obligations from a local fix.

- **Unsure → Tool.** Upgrade the moment a prototype gains a user, a server, or a release — and say so ("this is now Product tier; adding CI + versioning").
- **An explicit "just get it running — skip that for now" from the user overrides** (this chapter is HIGH PRIORITY at the core layer, C20): comply, but mark every skipped item **"deferred decision"** in the C19 self-decided list so it stays visible; never let it quietly disappear.
- **Existing codebase with its own conventions → consistency beats this chapter's preferences.** Follow the project's established layout, naming, and tooling; propose changes to them as a separate decision, never silently mix two styles.

## 17.1 Structural layering — separate UI, business logic, and data-access responsibilities [MANDATORY · Tool tier and above]

Three concerns need explicit ownership and boundaries. The prohibition is **responsibility entanglement** (business decisions, UI behavior, and concrete infrastructure driving one another), not the mere lexical coexistence of two concerns in one file. A thin adapter, framework-conventional single-file component, or composition root may colocate small responsibilities when its public contract and dependency direction remain clear:

| Concern | What belongs there | What must NOT be there |
|---|---|---|
| **Presentation / interface** (UI rendering, input handling, HTTP routing, CLI argument parsing) | Receiving input, calling the logic layer, rendering the result | Business rules, SQL/queries, file I/O, calls to external APIs |
| **Business logic / domain** (rules, decisions, calculations, orchestration of a use case) | The actual behavior of the product, expressed independent of how it is shown or stored | Framework UI objects, HTTP request/response objects, database handles, raw SQL |
| **Data access / infrastructure** (database, files, network, external services, device APIs) | Reading and writing data; translating between storage shapes and domain shapes | Business decisions ("if the user is premium then…"), rendering, anything that knows about the UI |

- **Dependency direction protects the domain**: presentation calls the use-case/domain layer, and infrastructure implements the required persistence/integration behavior. The domain must not import UI or concrete infrastructure. Data adapters MAY import **domain-owned types and ports** to construct domain values and implement domain-defined contracts; that is not a business-rule dependency. Infrastructure must not make business decisions, and the domain must not depend on a concrete database, file format, HTTP client, or vendor SDK. Ports-and-adapters/dependency-inversion architectures are valid when they preserve this boundary.
- **The entry file is wiring only** (`main` / `app` / `index` / `Application`): load config → construct components → connect them → start. A business rule in the entry file is a violation.
- **The swap test** (apply it when designing AND when reviewing): "If I replaced SQLite with MySQL, or the CLI with a web UI, or this vendor's API with another's — how many layers would I touch?" The correct answer is **one**. Three means the layering exists on paper only.
- **Smells that mean the rule is broken** — any one of these is a defect, not a style preference: SQL or `fetch`/HTTP calls inside a click handler or route handler; business rules inside a template / Compose function / view; database row objects passed all the way to the UI; one `main.py` / `index.js` / `MainActivity` of 1000+ lines doing everything; the data layer deciding what to display.
- **Ecosystem mapping** (examples, not mandates — use the stack's own conventional names): web backend = routes/controllers → services/use-cases → repositories/DAOs; Android = Activity/Fragment/Compose → ViewModel + UseCase → Repository → data sources; web frontend = components/pages → stores/hooks/services → API client; Python CLI/tool = `cli.py` → `core/` → `io/` or `adapters/`.

## 17.2 Module division — split by capability, with explicit boundaries [MANDATORY · Tool tier and above]

- **Split by business capability first, by layer second**: top-level modules are named after what the product does (`auth`, `orders`, `sync`, `voice`, `billing`), each internally layered per §17.1. Splitting by file type alone (`controllers/`, `models/`, `utils/` holding everything from every feature) is forbidden as the primary structure — it guarantees that every feature change touches every folder.
- **One responsibility per module**: every module must have a purpose statable in one plain sentence ("handles login, sessions and tokens"). Judge whether it has multiple independent **reasons to change**, not whether the sentence contains "and": closely related steps of one capability may remain together.
- **Explicit public surface**: each module exposes what others may use through one entry point (`index.ts` / `__init__.py` / a public interface / a `package` boundary) and everything else is internal. Other modules import **only** through that surface — reaching into another module's internals (`import { helper } from '../orders/internal/db-utils'`) is forbidden.
- **No cycles**: A imports B and B imports A → one of them is misplaced. Shared code moves **down** into a `core` / `common` / `shared` module that depends on nothing above it; it never moves sideways.
- **Size signals** (signals, not laws — a long but cohesive function is fine; a short tangled one is not): a file beyond roughly 300–500 lines, a function beyond roughly 50 lines, more than ~5 parameters, more than ~3 levels of nesting → stop and ask whether a responsibility is hiding inside. If yes, split; if no, say why it is cohesive and move on.
- **Directory map is part of the deliverable**: the README (§17.5) carries one line per top-level folder saying what lives there. If a folder cannot be described in one line, it is not one thing.
- **Naming is a boundary tool**: names say what a thing is for in the product's language (`InvoiceCalculator`, `sessionStore`), not how it is implemented (`DataHelper2`, `Manager`, `Utils`). A `utils` / `helpers` / `misc` module with more than a handful of unrelated functions is a dumping ground — redistribute its contents to the modules that own them.

## 17.3 Reuse and abstraction — extract confirmed repetition, not speculative frameworks [HIGH PRIORITY]

Both failure directions are real: AI-written code copy-pastes whole functions with one line changed, **and** AI-written code wraps every two lines in a "framework". This section guards both.

- **Rule of three**: reuse a suitable existing implementation first. When there is no suitable shared implementation and the common responsibility is still uncertain, write the first case directly; allow a small second copy and identify its twin. At the third occurrence, extract the shared part if the copies implement the same stable responsibility; similar-looking code with different responsibilities stays separate.
- **Search before you write** (C18 spirit, applied to code): before adding a helper, formatter, validator, or client — grep the codebase for an existing one; before adding a dependency — check the standard library and the dependencies already installed. "I didn't know we had one" is a search failure, not an excuse.
- **Variants of an established rule**: if copies must change together and differ only by a parameter or configuration value, keep one shared implementation. The limited second-copy allowance above includes a small whole function, not whole-file forks or repeated copies of an established rule.
- **Configuration over forking**: differences between environments or product variants (dev/prod, free/pro, phone/tablet) live in config read from one source of truth (C17), never in two diverging copies of a file. More generally, design for adaptability per §17.10 — configurable/extensible where things foreseeably vary, simple where they don't.
- **An abstraction must earn its keep** — it exists only if it has ≥2 real callers today or removes a real duplication, OR it is a domain-owned port required now to preserve the §17.1 dependency boundary (a port may have one adapter without being speculative). Forbidden over-engineering: an interface with a single implementation merely "for future flexibility" outside such a boundary; a `Base*Manager` hierarchy for one case; a factory that builds one type; a plugin system with one plugin; a dependency-injection container in a 500-line tool; microservices or a monorepo toolchain for a solo project; a wrapper around a wrapper that adds no meaning.
- **An abstraction that needs flags to behave differently per caller is two things** (`doThing(mode='A' | 'B')` with `if mode ==` branches throughout) → split it.
- **Name abstractions by what they do for the caller**, not by an opaque mechanism. Names such as `Handler` or `Processor` are acceptable when the ecosystem gives them a precise responsibility (for example, a route handler); a generic `DataHelper2` or `Manager` that hides unrelated duties is not.

## 17.4 Quality gates — the project verifies itself; humans supplement, never replace [MANDATORY · Tool tier and above; CI MANDATORY at Product tier]

**Iron law: changes verified only by hand is a forbidden quality model.** C6 makes the AI run build/tests/lint after every change; this section makes sure there is something to run.

- **New projects**: set up tier-appropriate tests and static checks as part of initial development.
- **Existing codebases**: run the existing gates and add the smallest automated regression or characterization test plus a runnable command for the behavior being changed. Add only the test/static-check setup needed to verify that change; do not turn a local fix into repository-wide tooling, CI setup, or cleanup.
- **Unrelated legacy gaps**: list them separately in §17.7; broad remediation requires an explicit user request (§17.6). If required verification for the current change cannot run, report it as blocked or not run, never passed.

### 17.4.1 Tests — what must exist

| Code | Minimum test |
|---|---|
| Every business-logic module (§17.1 middle layer) | Unit tests on its rules: the normal case, each boundary (empty / zero / max / malformed), and each failure path. Pure logic needs no mocks — if it does, the layering leaked |
| Every public entry point (API route, CLI command, message handler, screen action) | At least one end-to-end / integration test on the happy path **and** one on a failure path, through the real wiring |
| Every bug fix | A regression test that fails before the fix and passes after (§5.6 — the §5.2 minimal reproduction converts directly) |
| UI | Real-browser / on-device verification per chapter 7 — interactive/self verification uses a real browser available in this environment (§7.3 / §7.8); automate the critical paths as committed regression suites (Playwright / Espresso / Compose UI tests) where the platform allows — manual clicking is a supplement, and third-party browsers are not the default interactive carrier |

- **A feature = code + its tests + updated docs.** A feature delivered without its tests is reported as **partially done** (C3), never as done.
- **Tests must be deterministic and self-contained**: no dependency on the wall clock, network, or a developer's local files unless pinned or faked; run in any order; leave no state behind. A flaky test is a bug to fix — retrying it is a fallback and must be disclosed as such (C19).
- **One command runs everything** (`npm test` / `pytest` / `./gradlew test` / `go test ./...`), documented in the README. After the documented prerequisites (runtime, device, external service, or credentials explicitly required by the project) are present, one command completes the remaining setup and checks; no undocumented manual steps. If a test needs a database, the repo provides a documented way to get one (docker-compose service, in-memory substitute, fixture), or clearly identifies the authorized external test environment — never pretend that every device/cloud dependency is inherently self-contained.

### 17.4.2 Static checks — formatter, linter, type checker

- **Configured in the repo, committed, one command** (`npm run lint` / `ruff check . && ruff format --check .` / `./gradlew lint` / `go vet`): a formatter (style is never argued by hand), a linter, and a type checker where the language has one (TypeScript `tsc --noEmit`, Python `mypy`/`pyright`, Kotlin's compiler). Use the ecosystem's mainstream defaults (§11.3 research applies if unsure) — never hand-roll a style.
- **Run before every delivery** alongside tests (C6). A lint error you "will fix later" is a known problem delivered — forbidden by §12.4.
- **Existing codebase with many violations**: freeze a baseline scoped to existing rules/locations or a count that may only go down, not a blanket ignore that also exempts new code in the same legacy file. Changed lines must not add violations; record the baseline and the plan in `CHANGELOG_DEV.md`.

### 17.4.3 CI — one pipeline, green before overall completion or release [MANDATORY · Product tier]

- **A CI configuration lives in the repo** (GitHub Actions / GitLab CI / Gitea Actions / whatever the project's host provides — chosen by §11.3 if open) and runs on every push and pull request: install (from the lockfile) → static checks → tests → build. **A red pipeline must never be reported as green or as overall completion/release approval.** Failures introduced or touched by this change block its completion; evidence-backed **pre-existing failures** are reported separately with their baseline and do not silently become a new regression. A focused change whose required checks pass may be reported as **"this change is verified"**, but that is distinct from "the whole tree is healthy", overall Product completion, or release readiness, which remain blocked while the required pipeline is red. Broad remediation follows the authorized scope; separating the reports never converts a pre-existing red pipeline into a pass.
- **No remote or no CI host (local-only project)** → the equivalent is **one aggregate check command** (`npm run check` / `make check` / `./check.sh` / a Gradle task) chaining install-verify → lint → typecheck → test → build, run before every delivery, optionally wired as a pre-commit hook. The point is a single command that proves the **whole tree** is healthy — not only the file you touched.
- **Never weaken a gate to get green** — skipping a failing test, lowering a threshold, or disabling a lint rule to pass is a fallback with real side effects → C19 escalation stop; fix the cause.

## 17.5 Engineering configuration — reproducible build, pinned versions, clean repo, disciplined commits [MANDATORY]

### 17.5.1 Reproducibility — "works on my machine" is a bug

- **Dependency manifest + reproducible resolution artifacts, both committed where the ecosystem supports them**: `package.json` + `package-lock.json`/`pnpm-lock.yaml`/`yarn.lock`; `pyproject.toml` + `uv.lock`/`poetry.lock` (or a fully pinned `requirements.txt` with exact `==` versions and appropriate hashes); Gradle wrapper + version catalog (`gradle/libs.versions.toml`) with pinned plugin/library versions and the ecosystem's verification metadata where applicable; `go.mod` + `go.sum`; `Cargo.lock`. The goal is reproducible dependency resolution, toolchain, and build inputs, not merely the presence of a file named "lockfile". An unconstrained manifest without such resolution information is an unreproducible build.
- **Runtime version pinned in the repo**: `.nvmrc` / `.node-version` + `engines` field; `.python-version` / an exact tested interpreter version, with `requires-python` retained as the compatibility **support range** rather than mistaken for a pin; Gradle wrapper version + JDK via toolchain. State both the supported range (where applicable) and the exact version used for verification in the README prerequisites.
- **Fresh-clone / clean-copy test** [MANDATORY at Product tier; HIGH PRIORITY at Tool tier]: validate the actual deliverable in an isolated subdirectory of the task scratch folder (C22), with source and destination kept separate, using the README's documented prerequisites and install → test → build commands, then remove only the verified temporary copy (leave nothing behind — §10.4 / tidiness). If the relevant change is committed, a true fresh clone may be used. With uncommitted work, create a **clean-copy test** from a tracked/allowed-file export that excludes ignored files, caches, dependency directories, and unrelated untracked content; do not call it a fresh clone and never create a commit merely to satisfy the check. Passing on the original working copy proves nothing about reproducibility — it may contain `node_modules`, a `.venv`, caches, or uncommitted files that were not part of the tested artifact. Do this on project creation, after dependency/build-config changes, and before a release.
- **Build is a command, not a ritual**: one documented command produces the artifact (`npm run build` / `./gradlew assembleRelease` / `python -m build` / `docker build`). Build outputs are never committed.

### 17.5.2 Configuration and secrets

- **`.env.example` (or `config.example.*`) committed, every key documented** with a comment saying what it is for and an example value; the real `.env` / local config is git-ignored. On adding a new config key: add it to the example file in the same change — a key that exists only in someone's local `.env` is a time bomb for the next clone.
- **No secrets in code or in committed config**, ever (chapter 8 §8.5; the §10.3 redaction discipline applies to the repo). Config is read from **one** place (C17's single source of truth) and passed down — never `process.env.X` / `os.getenv` sprinkled through the business layer. For anything intended for public distribution, the full §10.3 gate applies on top: sensitive classes beyond secrets (personal data, asset inventory) and exposure surfaces beyond the working tree (history, metadata, binaries).
- **`.gitignore` + cross-OS diff hygiene complete** from the first commit: dependency dirs (`node_modules/`, `.venv/`), build outputs (`dist/`, `build/`, `*.apk` unless intentionally released), environment files (`.env`, `.env.*.local`), IDE and OS files (`.idea/`, `.vscode/` personal settings, `.DS_Store`, `Thumbs.db`), caches and logs, **and the internal never-distributed records `DEPLOY_STATUS.md`, `CHANGELOG_DEV.md`, `.task-context.md`, and `*.local.md` (§10.3 / §10.5)**. Include `.gitattributes` (line-ending normalization) and `.editorconfig` (`18-collaboration-readiness.md` §18.4) so Windows, macOS, and Linux contributors never produce noisy CRLF/formatting diffs. Use the ecosystem's standard template as the base, then add project specifics.

### 17.5.3 README — the minimum that lets a stranger (or the next AI session) run it

What it is (two lines) → prerequisites with exact versions → install / run / test / lint / build commands (copy-paste ready, §9.4 spirit) → configuration keys (pointing to `.env.example`) → directory map (one line per top-level folder, §17.2) → how to deploy, if applicable (pointing to the deployment procedure, never containing server secrets — those stay in the local-only `DEPLOY_STATUS.md`). Update the README in the same change that changes any of these facts.

### 17.5.4 Version control and commit discipline

- **A repository exists from day one** for Tool tier and above: `git init` at project creation is a local, reversible setup step — do it without asking, together with the `.gitignore`.
- **Commits, tags, pushes, and PRs happen only on the user's explicit instruction or standing permission for this project** — publishing cadence belongs to the user (authorization for externally visible actions is re-confirmed each time and is never inherited from an earlier sentence). A push or publication to a public/shared destination additionally passes the §10.3 publication gate (content-class scan over tree + history + metadata, blast-radius report, this publication's confirmation) — commit discipline alone does not clear publication. **The AI's duty is to keep its own change committable and honestly scoped**: at every delivery, state what is uncommitted and propose the commit message(s); do not mix unrelated finished/unfinished work into a proposed commit. An existing dirty workspace is not permission to reorganize, stash, delete, or commit the user's other work — report its state instead.
- **One logical change per commit** — a refactor commit changes structure with **zero** behavior change (tests before == tests after); a feature commit changes behavior; a fix commit fixes one bug and adds its regression test. Mixing them in one commit is forbidden (§5.3 single-variable discipline applied to history). Message format: `type(scope): subject` in the imperative (Conventional Commits — `feat` / `fix` / `refactor` / `test` / `chore` / `docs`), subject ≤ 72 chars, body says *why* when the diff does not.
- **Never commit** build outputs, secrets, dependency directories, personal IDE settings, or the §10.3 records. Review the staged list before every commit (`git status` / `git diff --staged`); a broad `git add -A` is followed by a read of what it caught.
- **Versioning [Product tier]**: a semantic version (`MAJOR.MINOR.PATCH`) lives in the manifest (`package.json` `version`, `pyproject` `version`, Android `versionName` + monotonically increasing `versionCode`); bump it on every release; tag the release commit (`v1.4.0`, on the user's instruction like any commit); keep a **user-facing** `CHANGELOG.md` only when the project is distributed to others — it is a different document from the internal, never-distributed `CHANGELOG_DEV.md` (§10.2) and must never be confused with it.

## 17.6 Taking over a codebase that has none of this — safety net first, then strangle, never big-bang [MANDATORY]

Use steps 1–2 for an engineering assessment; assessment alone authorizes no edits. Steps 3–7 apply to explicitly requested engineering remediation. For a focused bug fix or feature, apply §17.4's scoped safety net instead of the full remediation checklist.

1. **Map before judging** (C18: enumerate the structure, never match from memory): list every top-level folder and its contents, entry points, dependency manifests, existing tests/lint/CI config (or their absence), repo state (`git log --oneline | head`, uncommitted changes, `.gitignore`).
2. **Score against §17.1–§17.5 → output the engineering gap table** (this IS the deliverable when the request was a question about engineering standards or structure):

   ```
   | Dimension | Current state (evidence) | Target | Priority | Effort |
   | Layering (17.1) | SQL inside route handlers in api/users.js:40-88; … | routes → services → repos | High | 2–3 sessions |
   | Modules (17.2) | single src/ with 41 files, utils.js 1800 lines | split by capability: auth / sync / voice … | High | … |
   | Reuse (17.3) | 6 near-identical fetch wrappers | one api client | Med | … |
   | Quality gates (17.4) | no tests, no lint, no CI | pytest + ruff + GitHub Actions | High | … |
   | Config/repo (17.5) | no lockfile, .env committed, no README run cmds | lockfile + .env.example + README | High | 1 session |
   | Collaboration (ch.18) | central 900-line router hotspot, author hardcoded path, no ARCHITECTURE/CONTRIBUTING | additive module registry + zero-secret bootstrap + contributor docs | High | 1–2 sessions |
   ```

3. **Safety net BEFORE moving any code** — in this order: (a) `git init` / commit the current state as the baseline if the repo is dirty or absent (on the user's instruction for the commit itself, §17.5.4); (b) lockfile + `.gitignore` + `.env.example`; (c) lint with a frozen baseline (§17.4.2); (d) **characterization tests** around the behavior you are about to touch — tests that pin down what the code does *today*, right or wrong, so the refactor can prove it changed nothing. **Refactoring without tests is just moving bugs around.**
4. **Strangle, don't rewrite**: extract one layer or one module at a time; each step is a verifiable milestone (§12.5) — tests green before and after, one refactor commit per step. A big-bang rewrite is forbidden unless the user explicitly chooses it after hearing the risk (the rewrite reproduces every undocumented behavior the old code had, or breaks users).
5. **Never mix a behavior change into a refactor step** (§17.5.4) — if a bug is found mid-refactor, finish the step, then fix the bug in its own step with its own regression test (chapter 5).
6. **New code follows the same responsibility goals from the first line, while respecting the existing architecture** — first map the project's established conventions (§17.0); apply §17.1–§17.2 within that mapping rather than introducing a second competing structure. New modules preserve clear boundaries even if their neighbours do not; leave each file you touch cleaner within the task's scope (no drive-by rewrites of untouched code — that is scope creep and hides the real change).
7. **Report progress as a dimension-by-dimension delta** of the gap table (C3): what moved from red to green this session, what remains, what the next step is.

## 17.7 Delivery reporting — the engineering-state line [HIGH PRIORITY · Tool tier and above]

Every development delivery report (C3 / C7) on a Tool-tier-or-above project includes **one compact engineering-state block** where the output contract permits, so the user can see the project's health without asking:

```
Engineering state [Tool|Product tier]: tests 42 passed / 0 failed (npm test) · lint clean · typecheck clean · build OK · fresh-clone test: passed | not run (reason) · collab-ready (ch.18): yes | <gaps> · uncommitted: 3 files (proposed commit: "feat(sync): …") · gaps vs ch.17–18: none | <list>
```

- Every item is a verified fact (C5) — "tests passed" means you ran them this turn and saw the count; "not run" always carries its reason.
- Gaps against this chapter are **listed, not hidden** — an honest "no CI yet (Tool tier; becomes mandatory when a server is added)" is correct; silence about a missing lockfile is not.
- Items the user chose to defer appear here AND in the C19 self-decided list as deferred decisions.

## 17.8 Forbidden list (quick reference)

- Responsibility entanglement across UI, business rules, and concrete data access (§17.1); a domain importing UI/concrete infrastructure or infrastructure making business decisions; business logic in the entry file. A data adapter implementing a domain-owned port is explicitly allowed
- `utils/` / `helpers/` / `common/` as the primary structure or as a dumping ground; reaching into another module's internals; circular imports (§17.2)
- Forking whole files or repeatedly copying an established rule instead of reusing it; a speculative interface/base class/factory/plugin system/DI container without a current boundary or duplication need (§17.3). A domain-owned port with one necessary adapter is not forbidden
- "Verified by hand" as the project's quality model; delivering a feature without its tests as "done"; a flaky test "fixed" by retrying; weakening a gate to get green; a red CI called overall Product completion or release-ready (§17.4)
- A manifest without a lockfile; an unpinned runtime; committed `.env` or secrets; a `.gitignore` missing build output / dependency dirs / the §10.3 records; a README without copy-paste run commands; passing only on the working copy and never from a fresh clone (§17.5)
- Committing, tagging, pushing, or opening PRs without the user's instruction for this project; mixing refactor and behavior change in one commit; `git add -A` without reading what it staged (§17.5.4)
- Publishing/open-sourcing without the §10.3 desensitization gate and blast-radius report; letting sensitive content sit in a public-facing tree "until push time"; hardcoding real sensitive values into a desensitization gate script; treating a force-push/history rewrite as proof a leak is gone (§10.3)
- Big-bang rewrite of a codebase you took over; refactoring with no tests around the code being moved; drive-by rewrites outside the task's scope (§17.6)
- Applying Product-tier ceremony to a 60-line script, or Script-tier laxity to something with users (§17.0)
- Silently inventing an implementation choice the user never specified (threshold, parameter, default, logic, design, architecture, UX) without referencing good prior work and without disclosing it (§17.9)
- Burying magic values or hardwired fixed behavior that a foreseeable new requirement/input would force you to edit stable core for; conversely, speculative flexibility with no real or foreseeable variation axis (§17.10 / §17.3)
- Shipping an unreadable, ungrouped or inaccessible interface without required interaction states or device coverage (§7.7). Respect the existing product design language and §7.10.
- An overlay (modal / popover / tooltip / dropdown / toast) that ordinary content can occlude; hardcoded popup coordinates without collision-aware flip/shift; a parent's `overflow:hidden` clipping a floating panel; z-index arms races with magic numbers (§7.11)
- Solo-author lock-in on Tool/Product projects (C21 / ch.18): central edit-hotspot files that every feature PR touches, author-machine hardcoded paths or mandatory private keys just to run local tests, trapping collaborator-needed architecture context inside git-ignored logs, or omitting `.gitattributes`/`.editorconfig`/`CONTRIBUTING.md` when sharing code
- Half-deleting a feature (C23 / §6.11): removing a UI control while leaving its exclusively-owned backend/state/test chain rotting, removing a backend capability while leaving a dead interactive control in the UI, OR deleting shared code/helpers without first proving zero active consumers across the codebase
- Delivering after unit/API tests alone without stepping into a real user's shoes to experience every big and small capability and fix discoverable friction (C25 / §6.12 / §7.12); or calling a bug-free hollow skeleton/toy implementation "done" when it fails to achieve the user's real product purpose and desired effect (C26 / §6.13)

## 17.9 Unspecified implementation choices — reference good prior work, borrow/reuse, and disclose [HIGH PRIORITY]

> **Rationale**: prevents silently inventing arbitrary thresholds, defaults, algorithms, UX flows, or architectural details when mature prior art exists; encourages deliberate cross-domain borrowing with full disclosure and persistent project notes.

**Scope — illustrative, not a closed list**: any implementation decision the user did not specify and that no reported problem forces. Examples: thresholds, parameters, defaults, limits, timeouts, retry/backoff counts, buffer/batch sizes, concurrency levels, algorithms, data structures, error-handling behavior, naming, architecture and module layout, UX / humanization details, feature design, and any other code-level choice. The examples are illustrations; the rule covers the whole class, so a choice not named here is still in scope.

**Do not silently invent.** For such a choice:

1. **Reference good prior work first** (C16 / §11.4): look at how quality existing solutions handle it — well-regarded open-source projects, official or comparable products, relevant papers, and good feature designs. **References need not be same-domain or same-category**: a different-kind or cross-domain work that offers a transferable idea is a valid reference. **Borrowing / reusing a meaningful design, value, or approach is encouraged**, not something to avoid; adapt it to this project's constraints rather than copying blindly.
2. **Choose with a rationale** grounded in that reference or in the project's actual constraints — not an arbitrary default pulled from nowhere.
3. **Disclose** in the C19 self-decided list: the chosen value/design, why, the reference/source if borrowed, the impact, and how hard it is to change. The user must be able to see decisions they never asked about.
4. **Escalate consequential choices**: an unapproved change to product semantics, money, data, external commitments or a hard-to-reverse decision requires review. Reversible details in the existing design language are routine. Record material choices and sources under C19.
5. **Persist useful learnings**: when a reference yields a useful, reusable insight / design / value, write it into a short document in the project directory (e.g., `docs/design-references.md`, using `templates/design-references.template.md`) — what was borrowed, from where, and why it fits — so it survives context compression and later sessions or collaborators can reuse it instead of re-learning. Place it per §10.4; if the project is public, keep the document desensitized (§10.3).

**Neutral and broad**: this is not limited to numeric parameters — any unspecified logic, design, architecture, or UX choice is in scope; references may be cross-domain, and useful learnings are persisted to a project doc. Reusing a good external design is explicitly allowed and preferred over reinventing it; the obligation is to look, to choose deliberately, to tell the user, and to keep what was learned.

## 17.10 Design for adaptability — configurable and extensible where things vary, simple where they don't [HIGH PRIORITY]

> **Rationale**: features and designs written as rigid hardcoded literals force invasive edits into stable core whenever inputs, environments, or foreseeable requirements change — aim between brittle rigidity and speculative over-abstraction.

**Principle**: design so that foreseeable change is absorbed by config / data / extension, not by editing stable core logic. Flexibility must be grounded in real or foreseeable variation — this is NOT a license for speculative frameworks (§17.3 still forbids those). Rigidity and speculative over-engineering are the two failure modes; aim between them.

1. **No buried magic / fixed behavior**: values and behavior that may foreseeably vary — thresholds, limits, formats, providers, endpoints, feature toggles, business rules, user-facing copy, layout breakpoints, validation rules — live in config / constants / data read from one source of truth (C17), not scattered literals or hardwired branches.
2. **Consider variation upfront**: before building, enumerate the axes that may vary or break — inputs, environments, scales, product variants, failure modes, likely future requirements — and put seams (config, data-driven tables, a strategy/adapter at the boundary) at those axes. Handle the unforeseen gracefully: validate input, sane defaults, clear errors or degradation — not a crash or a silent wrong result.
3. **Extend, don't rewrite**: prefer designs where a new requirement is met by adding data / config / an adapter rather than modifying stable core (open/closed spirit); data-driven or policy-driven tables over long if-else chains on hardcoded cases.
4. **Balance with §17.3**: configurable where it actually varies; simple and direct where it doesn't. Do not add plugins / DI / abstractions with no current or foreseeable variation axis.
5. **Disclose** the chosen variation seams and defaults in the C19 self-decided list (§17.9).

**Neutral and broad**: applies to features, designs, thresholds, UX flows, and architecture — not just numeric parameters. The test: "when a reasonable new requirement or input arrives, can this absorb it without rewriting stable core?" If not, and the variation was foreseeable, add the seam now.
