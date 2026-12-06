# Contributing Guide

> Maintained per `working-rules-skill` C23 / Chapter 18 §18.5 so any contributor on Windows, macOS, or Linux can set up, verify, and submit changes without tribal knowledge.

## 1. Prerequisites
- Runtime & exact tested version:
- Package manager:

## 2. Secret-Free Local Setup & Verification (§18.2)
No private API keys or production server credentials are needed to run local development or the test suite:

```bash
# 1. Install locked dependencies
<install command>

# 2. Initialize local config with safe offline/stub defaults
cp .env.example .env   # PowerShell: Copy-Item .env.example .env

# 3. Run the single aggregate verification gate (format + lint + typecheck + tests + build)
<single check command>
```

## 3. Adding or Changing a Feature Without Merge Conflicts (§18.1)
- Read `ARCHITECTURE.md` first for module boundaries, dependency direction, and additive registration seams.
- Keep new capability code, schemas, and tests inside its own capability slice rather than expanding shared central files.
- Open an Issue first before starting a broad cross-cutting refactor.

## 4. Pull Request & Commit Standards (§17.5.4 / §18.4)
- **One logical change per PR/commit**: never mix structural refactoring with behavior changes in the same commit.
- **Conventional Commits**: `feat(scope): ...`, `fix(scope): ...`, `refactor(scope): ...`, `test(scope): ...`, `docs(scope): ...`.
- **Tests required**: every new feature includes unit + boundary tests; every bug fix includes a regression test that fails before the fix and passes after.
- **Line endings & formatting**: `.gitattributes` and `.editorconfig` enforce UTF-8 + LF; run the formatter before pushing so diffs stay clean across Windows, macOS, and Linux.
- **Privacy & security (§10.3)**: never commit `.env`, real credentials, personal file paths (`C:\Users\<username>\<project>`), server IPs, or local-only logs (`DEPLOY_STATUS.md`, `CHANGELOG_DEV.md`, `.task-context.md`).
