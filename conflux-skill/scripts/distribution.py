"""Shared, explicit distribution policy. No directory-wide copy or deletion."""
from __future__ import annotations

import hashlib
import os
import pathlib
import stat
import tempfile
from dataclasses import dataclass

Path = pathlib.Path
# Changes to this list or a blank template require an explicit review.
FILES = frozenset("""\
LICENSE
README.md
SKILL.md
evals/README.md
evals/cases.jsonl
evals/run.example.jsonl
evals/scenarios.md
framework-annotations.md
hooks/README.md
hooks/claude-code.settings.example.json
hooks/cursor.hooks.example.json
hooks/git-pre-push
references/05-bug-root-cause.md
references/06-code-self-test.md
references/07-frontend-verify.md
references/08-full-check.md
references/09-server-deploy.md
references/10-project-archives.md
references/11-research-tech-selection.md
references/12-deep-thinking.md
references/13-subagent.md
references/14-rule-maintenance.md
references/15-memory-banks.md
references/16-prediction.md
references/17-engineering-standards.md
references/18-collaboration-readiness.md
references/19-ai-app-engineering.md
rules.json
scripts/check_artifact_location.py
scripts/check_output_gates.py
scripts/desensitize_scan.py
scripts/distribution.py
scripts/guard_dangerous_cmd.py
scripts/install_skill.py
scripts/score_evals.py
scripts/task_state.py
scripts/validate_skill.py
scripts/vault_sync.py
templates/ARCHITECTURE.template.md
templates/CHANGELOG_DEV.template.md
templates/CONTRIBUTING.template.md
templates/DEPLOY_STATUS.template.md
templates/design-references.template.md
templates/observations.example.json
templates/task-context.template.md
templates/task.example.json
user-framework.md
""".splitlines())
TEMPLATES = {
    "user-framework.md": "e650481973933d14b7fbe5de680d817883e089ce96d76157f9ae5992cafdc833",
    "framework-annotations.md": "c1863b7e9951f6246b98460f9cb9ddae2703e4e9f9f1bf2581402a77f7190016"
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blank_template(name: str, data: bytes) -> bool:
    # Unknown formats and unrecognized edits are preserved, even with a zero counter.
    digest = hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()
    return name in TEMPLATES and digest == TEMPLATES[name]


def separate_roots(left: Path, right: Path) -> None:
    a, b = left.resolve(), right.resolve()
    if a == b or a in b.parents or b in a.parents:
        raise ValueError("Source and destination must be distinct, non-nested directories")
    for root in (left, right):
        if not str(root) or "<" in str(root) or ">" in str(root):
            raise ValueError("Resolve placeholder paths before copying")
        if root.exists() and not root.is_dir():
            raise ValueError(f"Not a directory: {root}")


@dataclass(frozen=True)
class Entry:
    state: str
    digest: str = ""


def inspect(root: Path, rel: str) -> Entry:
    if rel not in FILES:
        raise ValueError(f"Unlisted path: {rel}")
    path = root
    try:
        for part in Path(rel).parts:
            path = path / part
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
                return Entry("linked")
            if path != root / rel and not stat.S_ISDIR(info.st_mode):
                return Entry("unreadable")
        if not stat.S_ISREG(info.st_mode):
            return Entry("unreadable")
        contents = path.read_bytes()
        if rel in TEMPLATES and not blank_template(rel, contents):
            return Entry("protected")
        return Entry("copyable", hashlib.sha256(contents).hexdigest())
    except FileNotFoundError:
        return Entry("missing")
    except OSError:
        return Entry("unreadable")


@dataclass(frozen=True)
class Change:
    rel: str
    source: Entry
    target: Entry
    action: str


def plan(source: Path, target: Path, *, install: bool = False) -> list[Change]:
    separate_roots(source, target)
    changes = []
    for rel in sorted(FILES):
        src, dst = inspect(source, rel), inspect(target, rel)
        if "linked" in (src.state, dst.state) or "unreadable" in (src.state, dst.state):
            action = "blocked"
        elif "protected" in (src.state, dst.state):
            action = "preserve"
        elif src.state == "missing":
            action = "incomplete" if install else "target-only" if dst.state != "missing" else "absent"
        elif dst.state == "missing":
            action = "add"
        elif src == dst:
            action = "same"
        elif rel in TEMPLATES:
            action = "preserve"
        else:
            action = "update" if install else "conflict"
        changes.append(Change(rel, src, dst, action))
    return changes


def apply_change(source: Path, target: Path, change: Change, *, force: bool = False) -> None:
    if change.action not in ("add", "update") and not (force and change.action == "conflict"):
        raise ValueError(f"Not a copy operation: {change.rel}")
    rel = change.rel
    if rel in TEMPLATES and change.target.state != "missing":
        raise ValueError("Cannot replace a personal template")
    if inspect(source, rel) != change.source or inspect(target, rel) != change.target:
        raise ValueError(f"Changed during review: {rel}. Re-plan before copying")
    src, dst = source / rel, target / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    # Stage inside the destination directory. Publish only verified bytes.
    with tempfile.NamedTemporaryFile(dir=dst.parent, prefix=".conflux-", delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(src.read_bytes())
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        tmp.chmod(stat.S_IMODE(src.stat().st_mode))
        if sha256_file(tmp) != change.source.digest or inspect(target, rel) != change.target:
            raise ValueError(f"Copy input changed: {rel}")
        if change.target.state == "missing":
            # Exclusive create, including when another process created a personal file.
            with dst.open("xb") as output:
                output.write(tmp.read_bytes())
            dst.chmod(stat.S_IMODE(tmp.stat().st_mode))
        else:
            os.replace(tmp, dst)
        if sha256_file(dst) != change.source.digest:
            raise ValueError(f"Verification failed: {rel}")
    finally:
        tmp.unlink(missing_ok=True)
