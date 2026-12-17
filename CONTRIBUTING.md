# Contributing to `conflux-skill`

Thank you for helping improve `conflux-skill`! This repository follows its own **Multi-Contributor Collaboration Readiness** rules (`C21` / `references/18-collaboration-readiness.md`) and **Rule Maintenance** discipline (`references/14-rule-maintenance.md`).

欢迎参与共建！本仓库自身遵循 `C21`（多人协作就绪规范）与第 14 章（规则维护规范），无需任何私有密钥即可在本地完成全套校验。

## 1. Prerequisites / 环境准备
- Python `>= 3.10` (standard library only — zero third-party packages required)
- Git

## 2. Single-Command Validation / 一键全量自检
Before opening a Pull Request, run the single validation command from the repository root:

```bash
python conflux-skill/scripts/validate_skill.py
```

This checks:
1. Zero broken `§X.Y` cross-references across `SKILL.md` and `references/ (chapters 05–19)`;
2. Every relative file path cited in `SKILL.md` exists on disk;
3. `user-framework.md` (5-column tables) and `framework-annotations.md` remain clean, unpopulated blank templates;
4. All Python scripts in `scripts/` compile cleanly;
5. `scripts/desensitize_scan.py` runs repository checks. Review remaining surfaces before release.
6. Offline contract and integration tests exercise scripts and fixtures. Review `conflux-skill/evals/README.md` before changing behavior.

When adding files, update the explicit list in `scripts/distribution.py`. A reviewed blank template change requires updating its normalized SHA-256. Update `rules.json` and the corresponding scenarios together.

## 3. Adding or Modifying Rules Without Merge Conflicts (`§14.1` / `§18.1`)
1. **Deduplicate first (`§14.1`)**: check `C1–C26` and `references/ (chapters 05–19)` for overlap before drafting new rules; merge into the home chapter rather than duplicating.
2. **Keep rules neutral & broad (`§17.9` / `C21`)**: express underlying engineering invariants rather than locking rules to a single vertical framework or personal machine setup.
3. **Where things live (`§14.3`)**:
   - Every-turn core behaviors -> `SKILL.md` (`C#`)
   - Scenario-specific procedures -> `conflux-skill/references/<NN>-<topic>.md`
   - Reusable project document skeletons -> `conflux-skill/templates/`
   - Deterministic enforcement scripts -> `conflux-skill/scripts/` & `hooks/`
   - Evaluation scenarios -> `conflux-skill/evals/scenarios.md`
4. **Privacy red line (`§10.3`)**: NEVER commit real API keys, server IPs, personal usernames/paths (`C:\Users\<username>\<project>`), `DEPLOY_STATUS.md`, `CHANGELOG_DEV.md`, or populated `user-framework` / `*.local.md` files. Use `<username>` and RFC 5737 documentation IPs (`203.0.113.10`, `192.0.2.x`) in examples.
5. **Commit style (`§17.5.4`)**: one logical change per commit/PR using Conventional Commits (`feat(rules): ...`, `fix(hooks): ...`, `docs: ...`).
