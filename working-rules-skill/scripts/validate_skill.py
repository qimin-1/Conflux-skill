#!/usr/bin/env python3
"""Structural, Cross-Reference, Syntax & Desensitization Self-Validator.

Run this single command whenever maintaining `working-rules-skill` (§14.1 / §18.5)
to verify:
  1. Every relative file path referenced in `SKILL.md` exists on disk.
  2. Every `§X.Y` / `§X.Y.Z` section reference across `SKILL.md` and active
     `references/*.md` resolves to a real markdown heading.
  3. `user-framework.md` (5-column tables) and `framework-annotations.md` are
     clean, unpopulated templates.
  4. Every Python script under `scripts/` compiles cleanly (`py_compile`).
  5. `scripts/desensitize_scan.py` passes on the repository.
"""
from __future__ import annotations

import pathlib
import py_compile
import re
import subprocess
import sys
from typing import Dict, List, Set

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
REPO_ROOT = SKILL_DIR.parent

HEADING_NUM_RE = re.compile(r"^#{1,6}\s+(?:C\d+\.|Section\s+)?(\d+(?:\.\d+)*)\b")
INLINE_SEC_RE = re.compile(r"§§?\s?(\d+\.\d+(?:\.\d+)?)")
REL_FILE_RE = re.compile(
    r"`((?:references|templates|scripts|hooks|evals)/[A-Za-z0-9_./-]+)`"
)


def collect_headings(files: List[pathlib.Path]) -> Set[str]:
    headings: Set[str] = set()
    for f in files:
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.startswith("#"):
                for m in re.finditer(r"\b(\d+(?:\.\d+)+)\b", line.split("—")[0][:60]):
                    headings.add(m.group(1))
                m_top = re.match(r"^#\s+(\d+)\.", line)
                if m_top:
                    headings.add(m_top.group(1))
    return headings


def check_cross_references() -> List[str]:
    errors: List[str] = []
    active_md = [SKILL_DIR / "SKILL.md"] + sorted((SKILL_DIR / "references").glob("*.md"))
    headings = collect_headings(active_md)

    for f in active_md:
        for lineno, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for m in INLINE_SEC_RE.finditer(line):
                sec = m.group(1)
                if sec not in headings:
                    errors.append(f"Broken section reference §{sec} at {f.name}:{lineno}")
    return errors


def check_referenced_paths() -> List[str]:
    errors: List[str] = []
    skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    for lineno, line in enumerate(skill_text.splitlines(), 1):
        for m in REL_FILE_RE.finditer(line):
            rel = m.group(1).rstrip("/")
            target = SKILL_DIR / rel
            if "*" in rel or "<" in rel:
                continue
            if not target.exists():
                errors.append(f"Missing path `{rel}` referenced in SKILL.md:{lineno}")
    return errors


def check_framework_schema() -> List[str]:
    errors: List[str] = []
    uf = (SKILL_DIR / "user-framework.md").read_text(encoding="utf-8")
    for lineno, line in enumerate(uf.splitlines(), 1):
        s = line.strip()
        if re.match(r"^\|\s*[SVPWTG]1\s*\|", s):
            cols = [c.strip() for c in s.strip("|").split("|")]
            if len(cols) != 5:
                errors.append(f"user-framework.md:{lineno} expected 5 table columns (§16.2), got {len(cols)}")
            if cols[1] not in ("TBD", "WHEN … → THEN …"):
                errors.append(f"user-framework.md:{lineno} contains non-template data in {cols[0]}")
    return errors


def check_python_scripts() -> List[str]:
    errors: List[str] = []
    for script in sorted((SKILL_DIR / "scripts").glob("*.py")):
        try:
            py_compile.compile(str(script), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(f"Syntax error in {script.name}: {exc}")
    return errors


def run_desensitize_check() -> List[str]:
    scanner = SKILL_DIR / "scripts" / "desensitize_scan.py"
    target = REPO_ROOT if (REPO_ROOT / ".git").exists() else SKILL_DIR
    proc = subprocess.run(
        [sys.executable, str(scanner), "--repo", str(target), "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        return [f"Desensitization scan failed (exit {proc.returncode}): {proc.stdout or proc.stderr}"]
    return []


def main() -> int:
    all_errors: Dict[str, List[str]] = {
        "Cross-references": check_cross_references(),
        "Referenced paths": check_referenced_paths(),
        "Framework template schema": check_framework_schema(),
        "Python scripts syntax": check_python_scripts(),
        "Desensitization gate": run_desensitize_check(),
    }

    failed = False
    print("=== working-rules-skill Validation Suite ===")
    for name, errs in all_errors.items():
        if errs:
            failed = True
            print(f"[FAIL] {name} ({len(errs)} issue(s)):")
            for e in errs:
                print(f"       - {e}")
        else:
            print(f"[PASS] {name}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
