# 17. Engineering Standards (Layering · Modules · Reuse · Quality Gates · Project Configuration)

**Triggers**: creating a new project / app / service / tool; adding a feature or module to an existing codebase; any refactor or "clean this up"; the user asks about 工程规范 / 架构 / 模块化 / 代码结构 / 工程化 (engineering standards, architecture, modularity, code structure); taking over an existing codebase for the first time (→ §17.6).

**Not triggered by**: pure Q&A; config-value edits (→ C19); server operations (→ chapter 9); one-off scripts — these get only the Script tier of §17.0, nothing more.

**Division of labor with the other chapters**: chapter 6 verifies **a change**; chapter 8 checks **a running system's correctness**; chapter 11 picks **what technology** to use; chapter 10 keeps the project's **records** (`CHANGELOG_DEV.md` / `DEPLOY_STATUS.md`). This chapter governs **the shape of the codebase itself** — how it is layered, split, de-duplicated, self-verified, and reproduced — so that it stays changeable after delivery. C6 says "run build/tests/lint"; this chapter says **the project must HAVE them**.

**Why this chapter exists**: a delivered project passed acceptance feature-by-feature yet arrived structurally unmaintainable — no separation of concerns, business logic tangled with UI and data access, no tests and no CI so every change had to be verified by hand, and a build that could not be reproduced from a fresh clone. Every feature worked; the codebase could still not be changed safely. The rule set had 21 core rules about *how the AI works* and zero about *what the AI's output must be shaped like*. This chapter closes that gap.

## 17.0 Scale the standard to the project — the tier gate [MANDATORY]

Classify the project **before** applying anything below; state the tier in the reply (one phrase). Over-engineering a throwaway script is as much a violation as under-engineering a product (red line: process inflation — fewer rules feel more natural, not more).

| Tier | What it is | What this chapter requires |
|---|---|---|
| **Script** | One file (or two), run by the author only, no persistent state beyond its own output, not iterated across sessions | Only: dependencies + runtime version noted in a header comment; a one-line "how to run" at the top. Nothing else from this chapter |
| **Tool / Prototype** | Multi-file; iterated across sessions; runs locally for the author; no outside users yet | §17.1–§17.3 in full; §17.4 without CI (tests on core logic + lint/format, one command); §17.5 in full except CI/versioning |
| **Product / Service** | Has users other than the author, OR runs on a server / phone / is distributed / open-sourced / sold | Everything: §17.1–§17.5 including CI, versioning, fresh-clone test, and the §17.7 engineering-state line in every delivery report |

**Scope of §§17.4–17.5**: within the project's tier, new projects and explicitly authorized whole-project remediation apply these requirements to the whole project. For a focused change in an existing project, "every module / entry point" means the new or changed behavior plus affected integration paths; new test, lint, CI, and configuration setup is limited to what that verification needs. Run existing gates; record unrelated legacy gaps without widening the task. Unchanged modules do not acquire new test or tooling obligations from a local fix.

- **Unsure → Tool.** Upgrade the moment a prototype gains a user, a server, or a release — and say so ("this is now Product tier; adding CI + versioning").
- **An explicit "just get it running — skip that for now" from the user overrides** (this chapter is HIGH PRIORITY at the core layer, C22): comply, but mark every skipped item **"deferred decision"** in the C21 self-decided list so it stays visible; never let it quietly disappear.
- **Existing codebase with its own conventions → consistency beats this chapter's preferences.** Follow the project's established layout, naming, and tooling; propose changes to them as a separate decision, never silently mix two styles.

## 17.1 Structural layering — UI, business logic, and data access never live in one place [MANDATORY · Tool tier and above]

Three concerns, three homes. No single function, class, or file may contain more than one of them:

| Concern | What belongs there | What must NOT be there |
|---|---|---|
| **Presentation / interface** (UI rendering, input handling, HTTP routing, CLI argument parsing) | Receiving input, calling the logic layer, rendering the result | Business rules, SQL/queries, file I/O, calls to external APIs |
| **Business logic / domain** (rules, decisions, calculations, orchestration of a use case) | The actual behavior of the product, expressed independent of how it is shown or stored | Framework UI objects, HTTP request/response objects, database handles, raw SQL |
| **Data access / infrastructure** (database, files, network, external services, device APIs) | Reading and writing data; translating between storage shapes and domain shapes | Business decisions ("if the user is premium then…"), rendering, anything that knows about the UI |

- **Dependency direction is one-way**: presentation → logic → data. The logic layer never imports UI code; the data layer never imports business rules. A backwards import is a layering break — fix it, do not "just this once".
- **The entry file is wiring only** (`main` / `app` / `index` / `Application`): load config → construct components → connect them → start. A business rule in the entry file is a violation.
- **The swap test** (apply it when designing AND when reviewing): "If I replaced SQLite with MySQL, or the CLI with a web UI, or this vendor's API with another's — how many layers would I touch?" The correct answer is **one**. Three means the layering exists on paper only.
- **Smells that mean the rule is broken** — any one of these is a defect, not a style preference: SQL or `fetch`/HTTP calls inside a click handler or route handler; business rules inside a template / Compose function / view; database row objects passed all the way to the UI; one `main.py` / `index.js` / `MainActivity` of 1000+ lines doing everything; the data layer deciding what to display.
- **Ecosystem mapping** (examples, not mandates — use the stack's own conventional names): web backend = routes/controllers → services/use-cases → repositories/DAOs; Android = Activity/Fragment/Compose → ViewModel + UseCase → Repository → data sources; web frontend = components/pages → stores/hooks/services → API client; Python CLI/tool = `cli.py` → `core/` → `io/` or `adapters/`.

## 17.2 Module division — split by capability, with explicit boundaries [MANDATORY · Tool tier and above]

- **Split by business capability first, by layer second**: top-level modules are named after what the product does (`auth`, `orders`, `sync`, `voice`, `billing`), each internally layered per §17.1. Splitting by file type alone (`controllers/`, `models/`, `utils/` holding everything from every feature) is forbidden as the primary structure — it guarantees that every feature change touches every folder.
- **One sentence per module**: every module must have a responsibility statable in one plain sentence ("handles login, sessions and tokens"). If the sentence needs "and also…", it is two modules.
- **Explicit public surface**: each module exposes what others may use through one entry point (`index.ts` / `__init__.py` / a public interface / a `package` boundary) and everything else is internal. Other modules import **only** through that surface — reaching into another module's internals (`import { helper } from '../orders/internal/db-utils'`) is forbidden.
- **No cycles**: A imports B and B imports A → one of them is misplaced. Shared code moves **down** into a `core` / `common` / `shared` module that depends on nothing above it; it never moves sideways.
- **Size signals** (signals, not laws — a long but cohesive function is fine; a short tangled one is not): a file beyond roughly 300–500 lines, a function beyond roughly 50 lines, more than ~5 parameters, more than ~3 levels of nesting → stop and ask whether a responsibility is hiding inside. If yes, split; if no, say why it is cohesive and move on.
- **Directory map is part of the deliverable**: the README (§17.5) carries one line per top-level folder saying what lives there. If a folder cannot be described in one line, it is not one thing.
- **Naming is a boundary tool**: names say what a thing is for in the product's language (`InvoiceCalculator`, `sessionStore`), not how it is implemented (`DataHelper2`, `Manager`, `Utils`). A `utils` / `helpers` / `misc` module with more than a handful of unrelated functions is a dumping ground — redistribute its contents to the modules that own them.

## 17.3 Reuse and abstraction — extract confirmed repetition, not speculative frameworks [HIGH PRIORITY]

Both failure directions are real: AI-written code copy-pastes whole functions with one line changed, **and** AI-written code wraps every two lines in a "framework". This section guards both.

- **Rule of three**: reuse a suitable existing implementation first. When there is no suitable shared implementation and the common responsibility is still uncertain, write the first case directly; allow a small second copy and identify its twin. At the third occurrence, extract the shared part if the copies implement the same stable responsibility; similar-looking code with different responsibilities stays separate.
- **Search before you write** (C20 spirit, applied to code): before adding a helper, formatter, validator, or client — grep the codebase for an existing one; before adding a dependency — check the standard library and the dependencies already installed. "I didn't know we had one" is a search failure, not an excuse.
- **Variants of an established rule**: if copies must change together and differ only by a parameter or configuration value, keep one shared implementation. The limited second-copy allowance above includes a small whole function, not whole-file forks or repeated copies of an established rule.
- **Configuration over forking**: differences between environments or product variants (dev/prod, free/pro, phone/tablet) live in config read from one source of truth (C19), never in two diverging copies of a file.
- **An abstraction must earn its keep** — it exists only if it has ≥2 real callers today or removes a real duplication. Forbidden over-engineering: an interface with a single implementation "for future flexibility"; a `Base*Manager` hierarchy for one case; a factory that builds one type; a plugin system with one plugin; a dependency-injection container in a 500-line tool; microservices or a monorepo toolchain for a solo project; a wrapper around a wrapper that adds no meaning.
- **An abstraction that needs flags to behave differently per caller is two things** (`doThing(mode='A' | 'B')` with `if mode ==` branches throughout) → split it.
- **Name abstractions by what they do for the caller**, not by their mechanism; if you cannot name it without "Helper", "Util", "Manager", "Handler", "Processor", you have not yet found what it is.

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
| UI | Real-browser / on-device verification per chapter 7; automate the critical paths (Playwright / Espresso / Compose UI tests) where the platform allows — manual clicking is a supplement |

- **A feature = code + its tests + updated docs.** A feature delivered without its tests is reported as **partially done** (C3), never as done.
- **Tests must be deterministic and self-contained**: no dependency on the wall clock, network, or a developer's local files unless pinned or faked; run in any order; leave no state behind. A flaky test is a bug to fix — retrying it is a fallback and must be disclosed as such (C21).
- **One command runs everything** (`npm test` / `pytest` / `./gradlew test` / `go test ./...`), documented in the README; no manual setup beyond what is in the repo. If a test needs a database, the repo provides the way to get one (docker-compose service, in-memory substitute, fixture) — never "ask the developer to install X first".

### 17.4.2 Static checks — formatter, linter, type checker

- **Configured in the repo, committed, one command** (`npm run lint` / `ruff check . && ruff format --check .` / `./gradlew lint` / `go vet`): a formatter (style is never argued by hand), a linter, and a type checker where the language has one (TypeScript `tsc --noEmit`, Python `mypy`/`pyright`, Kotlin's compiler). Use the ecosystem's mainstream defaults (§11.3 research applies if unsure) — never hand-roll a style.
- **Run before every delivery** alongside tests (C6). A lint error you "will fix later" is a known problem delivered — forbidden by §12.4.
- **Existing codebase with many violations**: freeze a baseline (lint ignores for existing files, or a count that may only go down) so new code is held to the standard without a big-bang rewrite; record the baseline and the plan in `CHANGELOG_DEV.md`.

### 17.4.3 CI — one pipeline, green before "done" [MANDATORY · Product tier]

- **A CI configuration lives in the repo** (GitHub Actions / GitLab CI / Gitea Actions / whatever the project's host provides — chosen by §11.3 if open) and runs on every push and pull request: install (from the lockfile) → static checks → tests → build. **A red pipeline means the task is not done.**
- **No remote or no CI host (local-only project)** → the equivalent is **one aggregate check command** (`npm run check` / `make check` / `./check.sh` / a Gradle task) chaining install-verify → lint → typecheck → test → build, run before every delivery, optionally wired as a pre-commit hook. The point is a single command that proves the **whole tree** is healthy — not only the file you touched.
- **Never weaken a gate to get green** — skipping a failing test, lowering a threshold, or disabling a lint rule to pass is a fallback with real side effects → C21 escalation stop; fix the cause.

## 17.5 Engineering configuration — reproducible build, pinned versions, clean repo, disciplined commits [MANDATORY]

### 17.5.1 Reproducibility — "works on my machine" is a bug

- **Dependency manifest + lockfile, both committed**: `package.json` + `package-lock.json`/`pnpm-lock.yaml`/`yarn.lock`; `pyproject.toml` + `uv.lock`/`poetry.lock` (or a fully pinned `requirements.txt` with exact `==` versions); Gradle wrapper + version catalog (`gradle/libs.versions.toml`) with pinned plugin and library versions; `go.mod` + `go.sum`; `Cargo.lock`. A manifest without a lockfile is an unreproducible build.
- **Runtime version pinned in the repo**: `.nvmrc` / `.node-version` + `engines` field; `.python-version` / `requires-python`; Gradle wrapper version + JDK via toolchain; stated again in the README prerequisites with the exact version number.
- **Fresh-clone test** [MANDATORY at Product tier; HIGH PRIORITY at Tool tier]: clone (or copy) the repo into a **temporary directory**, run exactly the README's install → test → build commands, confirm they pass, then delete the temporary directory (leave nothing behind — §10.5 / tidiness). Do this on project creation, after any change to dependencies or build config, and before any release. Passing on the working copy proves nothing about reproducibility — the working copy has `node_modules`, a `.venv`, caches, and files that were never committed.
- **Build is a command, not a ritual**: one documented command produces the artifact (`npm run build` / `./gradlew assembleRelease` / `python -m build` / `docker build`). Build outputs are never committed.

### 17.5.2 Configuration and secrets

- **`.env.example` (or `config.example.*`) committed, every key documented** with a comment saying what it is for and an example value; the real `.env` / local config is git-ignored. On adding a new config key: add it to the example file in the same change — a key that exists only in someone's local `.env` is a time bomb for the next clone.
- **No secrets in code or in committed config**, ever (chapter 8 §8.5; the §10.4 redaction discipline applies to the repo as it does to chat logs). Config is read from **one** place (C19's single source of truth) and passed down — never `process.env.X` / `os.getenv` sprinkled through the business layer.
- **`.gitignore` complete** from the first commit: dependency dirs (`node_modules/`, `.venv/`), build outputs (`dist/`, `build/`, `*.apk` unless intentionally released), environment files (`.env`, `.env.*.local`), IDE and OS files (`.idea/`, `.vscode/` settings that are personal, `.DS_Store`, `Thumbs.db`), caches and logs, **and the two never-distributed records `DEPLOY_STATUS.md` + `CHANGELOG_DEV.md` (§10.3)**. Use the ecosystem's standard template as the base, then add project specifics.

### 17.5.3 README — the minimum that lets a stranger (or the next AI session) run it

What it is (two lines) → prerequisites with exact versions → install / run / test / lint / build commands (copy-paste ready, §9.4 spirit) → configuration keys (pointing to `.env.example`) → directory map (one line per top-level folder, §17.2) → how to deploy, if applicable (pointing to the deployment procedure, never containing server secrets — those stay in the local-only `DEPLOY_STATUS.md`). Update the README in the same change that changes any of these facts.

### 17.5.4 Version control and commit discipline

- **A repository exists from day one** for Tool tier and above: `git init` at project creation is a local, reversible setup step — do it without asking, together with the `.gitignore`.
- **Commits, tags, pushes, and PRs happen only on the user's explicit instruction or standing permission for this project** — publishing cadence belongs to the user (authorization for externally visible actions is re-confirmed each time and is never inherited from an earlier sentence — an earlier same-day "sync it once it's done" was deliberately not carried forward). **The AI's duty is to keep the work committable**: at every delivery, state what is uncommitted and propose the commit message(s); never leave a half-finished change mixed with a finished one in the tree.
- **One logical change per commit** — a refactor commit changes structure with **zero** behavior change (tests before == tests after); a feature commit changes behavior; a fix commit fixes one bug and adds its regression test. Mixing them in one commit is forbidden (§5.3 single-variable discipline applied to history). Message format: `type(scope): subject` in the imperative (Conventional Commits — `feat` / `fix` / `refactor` / `test` / `chore` / `docs`), subject ≤ 72 chars, body says *why* when the diff does not.
- **Never commit** build outputs, secrets, dependency directories, personal IDE settings, or the §10.3 records. Review the staged list before every commit (`git status` / `git diff --staged`); a broad `git add -A` is followed by a read of what it caught.
- **Versioning [Product tier]**: a semantic version (`MAJOR.MINOR.PATCH`) lives in the manifest (`package.json` `version`, `pyproject` `version`, Android `versionName` + monotonically increasing `versionCode`); bump it on every release; tag the release commit (`v1.4.0`, on the user's instruction like any commit); keep a **user-facing** `CHANGELOG.md` only when the project is distributed to others — it is a different document from the internal, never-distributed `CHANGELOG_DEV.md` (§10.2) and must never be confused with it.

## 17.6 Taking over a codebase that has none of this — safety net first, then strangle, never big-bang [MANDATORY]

Use steps 1–2 for an engineering assessment; assessment alone authorizes no edits. Steps 3–7 apply to explicitly requested engineering remediation. For a focused bug fix or feature, apply §17.4's scoped safety net instead of the full remediation checklist.

1. **Map before judging** (C20: enumerate the structure, never match from memory): list every top-level folder and its contents, entry points, dependency manifests, existing tests/lint/CI config (or their absence), repo state (`git log --oneline | head`, uncommitted changes, `.gitignore`).
2. **Score against §17.1–§17.5 → output the engineering gap table** (this IS the deliverable when the request was a question about engineering standards or structure):

   ```
   | Dimension | Current state (evidence) | Target | Priority | Effort |
   | Layering (17.1) | SQL inside route handlers in api/users.js:40-88; … | routes → services → repos | High | 2–3 sessions |
   | Modules (17.2) | single src/ with 41 files, utils.js 1800 lines | split by capability: auth / sync / voice … | High | … |
   | Reuse (17.3) | 6 near-identical fetch wrappers | one api client | Med | … |
   | Quality gates (17.4) | no tests, no lint, no CI | pytest + ruff + GitHub Actions | High | … |
   | Config/repo (17.5) | no lockfile, .env committed, no README run cmds | lockfile + .env.example + README | High | 1 session |
   ```

3. **Safety net BEFORE moving any code** — in this order: (a) `git init` / commit the current state as the baseline if the repo is dirty or absent (on the user's instruction for the commit itself, §17.5.4); (b) lockfile + `.gitignore` + `.env.example`; (c) lint with a frozen baseline (§17.4.2); (d) **characterization tests** around the behavior you are about to touch — tests that pin down what the code does *today*, right or wrong, so the refactor can prove it changed nothing. **Refactoring without tests is just moving bugs around.**
4. **Strangle, don't rewrite**: extract one layer or one module at a time; each step is a verifiable milestone (§12.5) — tests green before and after, one refactor commit per step. A big-bang rewrite is forbidden unless the user explicitly chooses it after hearing the risk (the rewrite reproduces every undocumented behavior the old code had, or breaks users).
5. **Never mix a behavior change into a refactor step** (§17.5.4) — if a bug is found mid-refactor, finish the step, then fix the bug in its own step with its own regression test (chapter 5).
6. **New code follows the standard from the first line, even inside old code** — a new module is laid out per §17.1–§17.2 even if its neighbours are not; leave each file you touch cleaner than you found it, **within the task's scope** (no drive-by rewrites of untouched code — that is scope creep and hides the real change).
7. **Report progress as a dimension-by-dimension delta** of the gap table (C3): what moved from red to green this session, what remains, what the next step is.

## 17.7 Delivery reporting — the engineering-state line [HIGH PRIORITY · Tool tier and above]

Every development delivery report (C3 / C7) on a Tool-tier-or-above project ends with **one compact engineering-state block**, so the user can see the project's health without asking:

```
Engineering state [Tool|Product tier]: tests 42 passed / 0 failed (npm test) · lint clean · typecheck clean · build OK · fresh-clone test: passed 2026-10-21 | not run (reason) · uncommitted: 3 files (proposed commit: "feat(sync): …") · gaps vs ch.17: none | <list>
```

- Every item is a verified fact (C5) — "tests passed" means you ran them this turn and saw the count; "not run" always carries its reason.
- Gaps against this chapter are **listed, not hidden** — an honest "no CI yet (Tool tier; becomes mandatory when a server is added)" is correct; silence about a missing lockfile is not.
- Items the user chose to defer appear here AND in the C21 self-decided list as deferred decisions.

## 17.8 Forbidden list (quick reference)

- A function/file mixing UI, business rules, and data access (§17.1); a backwards import (data → logic, logic → UI); business logic in the entry file
- `utils/` / `helpers/` / `common/` as the primary structure or as a dumping ground; reaching into another module's internals; circular imports (§17.2)
- Forking whole files or repeatedly copying an established rule instead of reusing it; an interface/base class/factory/plugin system/DI container with one real use (§17.3)
- "Verified by hand" as the project's quality model; delivering a feature without its tests as "done"; a flaky test "fixed" by retrying; weakening a gate to get green; a red CI called done (§17.4)
- A manifest without a lockfile; an unpinned runtime; committed `.env` or secrets; a `.gitignore` missing build output / dependency dirs / the §10.3 records; a README without copy-paste run commands; passing only on the working copy and never from a fresh clone (§17.5)
- Committing, tagging, pushing, or opening PRs without the user's instruction for this project; mixing refactor and behavior change in one commit; `git add -A` without reading what it staged (§17.5.4)
- Big-bang rewrite of a codebase you took over; refactoring with no tests around the code being moved; drive-by rewrites outside the task's scope (§17.6)
- Applying Product-tier ceremony to a 60-line script, or Script-tier laxity to something with users (§17.0)
