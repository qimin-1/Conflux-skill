# 18. Multi-Contributor & Open-Source Collaboration Readiness

**Triggers**: creating or extending any Tool-tier-or-above project (§17.0); preparing an existing project to open-source on GitHub/GitLab/Gitee or onboard collaborators; working in a repository with ≥2 human contributors or parallel agent branches (§13.8); the user asks about 多人协作 / 共同开发 / 开源协作 / 降低冲突 / 贡献指南 (multi-person collaboration, co-development, open-source readiness, conflict reduction, contributor onboarding).

**Not triggered by**: one-off throwaway scripts (Script tier in §17.0); pure Q&A; server-only operational commands (chapter 9).

**Division of labor with the other chapters**: chapter 17 governs **single-codebase structural maintainability** (layering, modules, DRY, quality gates, reproducibility); chapter 10 §10.3 governs **desensitization so private data never leaks when publishing**; chapter 13 §13.8 governs **parallel subagent execution**. This chapter governs **whether multiple people (or parallel branches) can understand, run, extend, and merge into the project concurrently without rewriting it from scratch** (core rule **C21**).

**Why this chapter exists — the "Solo AI Lock-In" trap**: AI-assisted development naturally optimizes for serial speed between *one author and one AI session*. Even when every feature works, solo-built AI projects routinely fail collaboration for five structural reasons:
1. **Central edit hotspots** — every new feature edits the same giant router, central switch/enum, monolithic state store, or catch-all config/schema file, causing guaranteed merge conflicts on parallel PRs;
2. **Author-machine & secret lock-in** — running or testing silently assumes the original author's OS, shell, local file paths, unseeded local state, or private API keys/accounts;
3. **Oral-tradition context monopoly** — architectural intent, invariants, and extension rules live only inside the author's private AI chat logs or git-ignored `CHANGELOG_DEV.md`, leaving external contributors blind;
4. **Implicit contracts & cross-OS diff noise** — undocumented module assumptions cause silent cross-module breakage, while missing `.gitattributes` / `.editorconfig` / locked formatters turn the first Windows-vs-macOS/Linux PR into a thousand-line CRLF/whitespace diff;
5. **Missing contributor workflow & fork-unsafe CI** — no `CONTRIBUTING.md`, no documented extension seam, and CI workflows that crash on external fork PRs because they require maintainer secrets.

Left unaddressed, opening a project to collaborators forces a full rewrite. Building neutral collaboration seams from Tool-tier day one costs almost nothing upfront and eliminates that rewrite cliff across **every domain and stack** (web, mobile, desktop, CLI, backend, library/SDK, plugin/skill, data/AI pipeline, game, or embedded software).

## 18.0 Scale to the collaboration stage — structural seams early, governance when shared [MANDATORY]

Structural lock-in is expensive to undo later; contributor governance docs take minutes to add when opening up. Scale requirements accordingly:

| Project stage (paired with §17.0) | Required from this chapter |
|---|---|
| **Script** (one-off, author-only, 1–2 files) | Exempt — keep it simple |
| **Tool / Prototype** (multi-file, currently solo, may grow or open up later) | **Structural readiness (§§18.1–18.4)**: parallel-safe module seams without central edit hotspots, OS/author-neutral secret-free local bootstrap, core architecture notes in repo, explicit boundary contracts, `.gitattributes` + `.editorconfig` |
| **Product / Shared / Open-Source** (≥2 contributors, OR published/open-sourced for external PRs) | **Full collaboration readiness (§§18.1–18.5)**: everything above PLUS `ARCHITECTURE.md`, `CONTRIBUTING.md`, fork-safe CI on PRs, backward-compatible contract evolution, and issue/PR workflow |

- **Neutrality rule**: apply the underlying structural invariants using each ecosystem's idiomatic conventions — never force web-specific or enterprise-specific boilerplate onto a CLI, library, mobile app, or static package.

## 18.1 Parallel-safe architecture — eliminate central edit hotspots [MANDATORY · Tool tier and above]

A codebase is parallel-safe only when two contributors can implement two independent capabilities on separate branches without colliding in the same central files.

1. **Vertical capability slices over scattered horizontal edits**: organize modules by capability (§17.2) so adding or modifying a capability keeps its handler/UI, domain logic, data adapter, config schema slice, and tests colocated inside that capability's own directory/module rather than editing five global files across the tree.
2. **Additive registration over monolithic switchboards**:
   - **Smell**: a single 1,000-line router, command dispatcher, giant `if/elif`/`switch` over feature types, single global Redux/state file, or monolithic translation/schema file that *every* PR must edit at the bottom (the #1 source of Git merge conflicts).
   - **Remedy**: use lightweight additive seams — per-capability sub-routers/command modules mounted from a thin declarative manifest or directory discovery, bounded handler maps/registries where each module exports a uniform descriptor, or modular schema/locale files composed at build/startup.
   - **Balance with §17.3**: a clean 15-line module descriptor table or ecosystem-standard router mount is NOT a speculative plugin framework. Keep registration explicit, typed, and greppable (avoid opaque reflection magic that hides call graphs); when a flat registry list is used, keep entries one-line and alphabetically sorted so adjacent Git additions merge cleanly.
3. **Isolate mutable state**: forbid shared global mutable dictionaries/singletons that unrelated modules read and write without an explicit contract. Pass explicit dependencies/context from the composition root (§17.1) so Contributor A's module cannot invisibly corrupt Contributor B's runtime state.
4. **The Two-Contributor Parallel Test** (run mentally when designing, and against `git log` when reviewing): *"If Alice implements capability X and Bob implements capability Y on separate branches today, how many existing lines in shared files must both touch?"* Target: **zero colliding lines** (at most independent one-line imports/mounts in a thin composition root).

## 18.2 Zero-tribal-knowledge & author-neutral bootstrap [MANDATORY · Tool tier and above]

A project is not collaborative if only the original author's machine and private accounts can run or test it.

1. **Zero author-machine coupling**:
   - Never hardcode absolute paths, drive letters, usernames, machine hostnames, personal ports occupied only on one PC, or undocumented global binaries.
   - Provide cross-platform task entry points (`package.json` scripts, `pyproject.toml` / `Makefile` / cross-platform Python/Node runner, Gradle wrapper) or document both POSIX (`bash`/`zsh`) and Windows (`PowerShell`) commands when OS-specific steps are unavoidable. Use path-joining APIs (`pathlib.Path`, `path.join`), never hardcoded `\` or `/` string concatenation.
2. **Secret-free local runnable & testable mode**:
   - A fresh contributor MUST be able to clone the repository, copy `.env.example` (or run one bootstrap command), and execute both the automated test suite (§17.4) and a basic local development run **without requesting private API keys, paid third-party credentials, or access to the author's staging/production servers**.
   - Where external services exist (LLMs, payment gateways, OAuth, S3, mailers, remote APIs), provide a documented **local/mock/stub adapter** behind the §17.1 infrastructure port plus deterministic seed/fixture data so core workflows and tests run offline out of the box.
3. **The Stranger Clone Test** (extends §17.5.1): could an unfamiliar developer on a different operating system go from `git clone` to a passing check command and a running local instance using **only** the committed README / `CONTRIBUTING.md`, with zero out-of-band messages to the author? Any hidden step is a defect to eliminate or script away.

## 18.3 Externalize shared context — end oral-tradition architecture [HIGH PRIORITY]

Solo AI projects fail handoffs when 100% of design rationale stays locked inside the author's private AI conversations or git-ignored local logs.

1. **Separate private operational logs from shared contributor knowledge**:
   - **Private & never distributed** (§10.3): `DEPLOY_STATUS.md` (live servers/IPs), `CHANGELOG_DEV.md` (granular turn-by-turn dev diary & local environment notes), `.task-context.md` (§10.5), private chat logs, and personal `user-framework` files.
   - **Shared & committed in-repo** (sanitized per §10.3): `README.md` (§17.5.3), `ARCHITECTURE.md` (template: `templates/ARCHITECTURE.template.md`), `CONTRIBUTING.md` (template: `templates/CONTRIBUTING.template.md`), `docs/design-references.md` (§17.9), and concise Architecture Decision Records (`docs/adr/`) when non-obvious trade-offs are made.
   - **Rule**: whenever a change introduces or alters a module boundary, extension convention, data invariant, or architectural trade-off that another developer would need to know before editing code, record the sanitized rule in `ARCHITECTURE.md` / `docs/` — **never leave collaborator-essential knowledge exclusively inside git-ignored `CHANGELOG_DEV.md`**.
2. **What `ARCHITECTURE.md` must answer in ≤2 pages**:
   - **System map**: top-level components/modules and how data/control flows through them;
   - **Dependency rules**: what may import what (§17.1–§17.2) and what is forbidden;
   - **Core invariants**: assumptions that must hold across changes (idempotency rules, concurrency/locking model, UTC/encoding/money contracts per §6.6.6, state-refresh contracts per C17);
   - **Extension points**: exact steps and files involved in adding the most common unit of work (e.g., a new command, endpoint, provider adapter, UI view, or rule).

## 18.4 Explicit boundary contracts & cross-OS diff hygiene [MANDATORY · Tool tier and above]

1. **Explicit contracts at module boundaries**:
   - Every module's public entry surface (§17.2) must declare explicit types/schemas, valid input ranges, side effects, and error/return contracts (rather than passing untyped `dict` / `any` bags across modules).
   - Write contract/boundary tests on public module interfaces so a contributor refactoring internals gets immediate red/green feedback without reading every downstream consumer.
2. **Cross-OS Git and formatting normalization from commit 1**:
   - Commit `.gitattributes` normalizing text line endings (`* text=auto eol=lf`, preserving `crlf` only for `.bat`/`.cmd` if required, and marking binary assets `binary`) — prevents Windows + macOS/Linux collaborators from overwriting whole files with CRLF-vs-LF diffs.
   - Commit `.editorconfig` (charset `utf-8`, indent style/size, trim trailing whitespace, insert final newline).
   - Commit deterministic formatter & linter configs (§17.4.2) pinned in the lockfile so every contributor's machine formats identically and `git blame` stays clean.
3. **Safe evolution of shared contracts** (Product / Shared tier):
   - Changing a public function signature, CLI flag, config key, API payload, plugin hook, or persisted file format in a shared project requires either coordinated internal call-site updates (§6.2–§6.3) OR a backward-compatible deprecation path + migration note when external callers/branches depend on it.

## 18.5 Contributor workflow & fork-safe verification [MANDATORY · Product / Shared / Open-Source tier]

When a repository is open-sourced, shared with a team, or receives external pull requests:

1. **`CONTRIBUTING.md` at repository root** (template: `templates/CONTRIBUTING.template.md`):
   - Prerequisites & supported OS/runtime versions;
   - Copy-paste local setup + secret-free run + single aggregate check command (`npm run check` / `make check` / `pytest` / `python scripts/validate_skill.py`);
   - How to add or modify a capability (pointing to `ARCHITECTURE.md` extension seams);
   - Branch, commit message (§17.5.4 Conventional Commits), and PR sizing rules ("one logical change per PR; discuss large architectural shifts in an Issue first");
   - Security/privacy reminder: never commit secrets, personal paths, or internal logs (§10.3).
2. **Fork-safe CI pipeline**:
   - Standard PR checks (install → format/lint → typecheck → unit/contract tests → build) MUST run and pass on **untrusted external fork PRs with zero access to repository secrets**.
   - **Security red line**: never expose private secrets to untrusted fork code (for example, misusing GitHub Actions `pull_request_target` to check out and execute PR code with maintainer secrets). Keep secret-requiring live-integration suites in separate maintainer-triggered or post-merge workflows.
3. **Issue & PR templates** (where hosted on GitHub/GitLab/Gitee): lightweight PR checklist reminding contributors to run the single check command, add tests for behavior changes, and keep PR scope focused.

## 18.6 Retrofitting a solo-built codebase for collaboration — decouple seams, don't rewrite [MANDATORY when opening an existing solo project]

When the user says "I want to open-source this / invite others to co-develop, but it was built solo": **do NOT default to a ground-up rewrite** (§17.6 anti-big-bang rule). Convert it into a collaboration-ready codebase incrementally in six verifiable steps:

1. **Desensitize tree + full Git history first** (`10-project-archives.md` §10.3 + `scripts/desensitize_scan.py`): block publication until credentials, personal paths, asset inventories, and private logs are absent from both HEAD and reachable history.
2. **Normalize cross-OS diff & one-command bootstrap**: add `.gitattributes`, `.editorconfig`, `.gitignore` (§17.5.2), `.env.example`, secret-free mock/stub defaults, and a single aggregate check command (§17.4.3).
3. **Break the top 1–3 merge-conflict hotspots**: inspect commit history (`git log --name-only` frequency or structural inspection) to spot central monolith files touched by every feature; put characterization tests around them (§17.6 step 3), then extract additive registration/capability seams (§18.1) one hotspot at a time.
4. **Extract tribal knowledge into shared docs**: distill module boundaries, invariants, and extension recipes out of code inspection and private `CHANGELOG_DEV.md` into clean, sanitized `ARCHITECTURE.md` + `CONTRIBUTING.md` (§18.3).
5. **Wire fork-safe CI** (§18.5) so incoming PRs self-verify automatically without maintainer intervention.
6. **Run the Clean-Copy Stranger Dry Run** (§17.5.1 + §18.2): export tracked files to an empty, isolated subdirectory of the project scratch folder (C22), follow `CONTRIBUTING.md` verbatim with no private `.env` secrets, confirm setup + check command pass, and clean up the temp copy.

## 18.7 Forbidden list (quick reference)

- Designing features so every new addition must edit the same central giant router, switch statement, global state store, or catch-all config file when an additive capability seam works (§18.1)
- Requiring the original author's OS, hardcoded paths, global unpinned tools, or private API keys/accounts just to boot locally or run the core test suite (§18.2)
- Locking architectural boundaries, invariants, and extension instructions exclusively inside git-ignored `CHANGELOG_DEV.md` or private chat logs while leaving the repo undocumented for collaborators (§18.3)
- Passing untyped grab-bag dictionaries across module boundaries with undocumented invariants; omitting `.gitattributes` / `.editorconfig` so Windows and macOS/Linux contributors fight CRLF/formatting diffs (§18.4)
- Shipping an open-source / multi-contributor repo without `CONTRIBUTING.md`, with CI that fails on fork PRs due to missing secrets, or with CI workflows that leak maintainer secrets to untrusted fork code (§18.5)
- Recommending a big-bang rewrite of a working solo codebase instead of incrementally extracting collaboration seams under characterization tests (§18.6 / §17.6)
