"""Offline repository and installed-package checks. Python 3.10+."""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

sys.dont_write_bytecode = True

from distribution import FILES, TEMPLATES, blank_template, inspect
from score_evals import rows, score
from task_state import evaluate, load_plan

SKILL_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_DIR.parent
SOURCE = SKILL_DIR.name == "conflux-skill" and (REPO_ROOT / ".github/workflows/validate.yml").is_file()
HEADING = re.compile(r"^#{1,6}\s+(\d+(?:\.\d+)*)\.?(?:\s|$)")
INLINE_SEC_RE = re.compile(r"§§?\s?(\d+(?:\.\d+)+)(?:\s*[–-]\s*§?(\d+(?:\.\d+)+))?")
REL_FILE_RE = re.compile(r"\x60((?:references|templates|scripts|hooks|evals)/[A-Za-z0-9_./-]+)\x60")
CODE = re.compile(r"\bC(\d+)\b")


def read(p):
    return p.read_text(encoding="utf-8")


def docs():
    files = [SKILL_DIR / "SKILL.md", SKILL_DIR / "README.md"]
    for d in ["references", "templates", "hooks", "evals"]:
        files += sorted((SKILL_DIR / d).glob("*.md"))
    if SOURCE:
        files += [REPO_ROOT / n for n in ("README.md", "ARCHITECTURE.md", "CONTRIBUTING.md")]
    return files


def collect_headings(files):
    return {m[1] for f in files for line in read(f).splitlines() if (m := HEADING.match(line))}


def sections():
    return collect_headings([SKILL_DIR / "SKILL.md", *sorted((SKILL_DIR / "references").glob("*.md"))])


def line_errors(line, headings, ids, count):
    errors = []
    for m in INLINE_SEC_RE.finditer(line):
        for sec in m.groups():
            if sec and sec not in headings:
                errors.append(f"Unknown §{sec}")
    for num in CODE.findall(line):
        if "C" + num not in ids:
            errors.append(f"Unknown C{num}")
    for end in re.findall(r"\bC1\s*[–-]\s*C(\d+)\b", line):
        if int(end) != len(ids):
            errors.append("Stale core range")
    for number in re.findall(r"(\d+)\s*(?:大(?:核心|典型)场景|walkthroughs|canonical scenarios)", line):
        if int(number) != count:
            errors.append("Wrong scenario count")
    return errors


def check_cross_references():
    errors = []
    catalog = json.loads(read(SKILL_DIR / "rules.json"))
    ids = set(catalog["rules"].values())
    headings = sections()
    count = len(re.findall("^## Scenario ", read(SKILL_DIR / "evals/scenarios.md"), re.M))
    for f in docs():
        for n, line in enumerate(read(f).splitlines(), 1):
            for error in line_errors(line, headings, ids, count):
                errors.append(f"{f.name}:{n} {error}")
    return errors


def check_referenced_paths():
    errors = []
    for f in docs():
        for n, line in enumerate(read(f).splitlines(), 1):
            for rel in REL_FILE_RE.findall(line):
                if re.fullmatch(r"references/\d{2}\.\.\d{2}", rel):
                    continue
                if not (SKILL_DIR / rel).exists() and not (f.parent / rel).exists():
                    errors.append(f"{f.name}:{n} unknown path {rel}")
            for rel in re.findall(r"\]\(([^()\s#]+)(?:#[^)]*)?\)", line):
                if ":" not in rel and not (f.parent / rel).exists():
                    errors.append(f"{f.name}:{n} invalid link {rel}")
    return errors


def check_framework_schema():
    return [f"{name} differs from the reviewed empty template" for name in TEMPLATES
            if not blank_template(name, (SKILL_DIR / name).read_bytes())]


def check_python_scripts():
    errors = []
    for script in sorted((SKILL_DIR / "scripts").glob("*.py")):
        try:
            compile(script.read_bytes(), str(script), "exec")
        except SyntaxError as exc:
            errors.append(f"{script.name}: {exc}")
    return errors


def check_catalog():
    errors = []
    entry = read(SKILL_DIR / "SKILL.md")
    cat = json.loads(read(SKILL_DIR / "rules.json"))
    ids = re.findall(r"^### (C\d+)\.", entry, re.M)
    if ids != [f"C{i}" for i in range(1, 27)] or list(cat["rules"].values()) != ids:
        errors.append("Core ID order or catalog mismatch")
    if cat["version"] != "2.0.2" or f"version: {cat['version']}\n" not in entry:
        errors.append("Version mismatch")
    if set(cat["previous"].values()) - cat["rules"].keys():
        errors.append("Unknown former rule target")
    chapter_files = {p.relative_to(SKILL_DIR).as_posix() for p in (SKILL_DIR / "references").glob("*.md")}
    if len(cat["chapters"]) != 15 or set(cat["chapters"].values()) != chapter_files:
        errors.append("Chapter catalog mismatch")
    if set(cat["base"]) != {"10", "12", "14", "16"} or cat["window"] != 500000:
        errors.append("Unexpected base or window")
    for scenario in cat["scenarios"]:
        plans = [load_plan(n, [scenario]) for n in (64000, 128000, 200000, 500000)]
        if len({tuple(p["required"]) for p in plans}) != 1 or len(plans[-1]["read"]) != 16:
            errors.append(f"Profile mismatch: {scenario}")
    for path in sorted(FILES):
        if inspect(SKILL_DIR, path).state != "copyable":
            errors.append(f"Missing or protected release file: {path}")
    if SOURCE:
        paths = {p.relative_to(SKILL_DIR).as_posix() for p in SKILL_DIR.rglob("*") if p.is_file()
                 and "__pycache__" not in p.parts and ".scratch" not in p.parts
                 and not p.name.endswith((".local.md", ".local.json", ".pyc"))}
        for rel in sorted(paths - FILES):
            errors.append(f"Review unlisted source file: {rel}")
    for f in (SKILL_DIR / "hooks").glob("*.json"):
        if not json.loads(read(f)).get("hooks"):
            errors.append(f"No hooks in {f.name}")
    return errors


def check_cases():
    cases = rows(SKILL_DIR / "evals/cases.jsonl")
    errors = []
    expected = [f"A{i:02d}" for i in range(1, 25)] + [f"D{i:02d}" for i in range(1, 7)]
    if [c["id"] for c in cases] != expected:
        errors.append("Case IDs or count mismatch")
    refs = {"§" + sec for sec in sections()} | set(json.loads(read(SKILL_DIR / "rules.json"))["rules"].values())
    for case in cases:
        if (case.get("kind") != ("agent" if case["id"].startswith("A") else "deterministic")
                or set(case["refs"]) - refs or not all(case.get(k) for k in
                    ("refs", "prompt", "setup", "observe", "must", "must_not"))):
            errors.append(f"Invalid evaluation case: {case['id']}")
    if score(cases, rows(SKILL_DIR / "evals/run.example.jsonl"))["unknown"] != 23:
        errors.append("Grading example should be incomplete")
    if evaluate(*[json.loads(read(SKILL_DIR / "templates" / name))
                  for name in ("task.example.json", "observations.example.json")])["evidence"] != "matched":
        errors.append("Task example inconsistent")
    return errors


def run_desensitize_check():
    target = REPO_ROOT if SOURCE else SKILL_DIR
    proc = subprocess.run([sys.executable, "-B", "-X", "utf8", str(SKILL_DIR / "scripts/desensitize_scan.py"),
                           "--repo", str(target), "--json"], capture_output=True, text=True, encoding="utf-8")
    if proc.returncode:
        return [f"Scan failed (exit {proc.returncode}). Review scanner findings locally."]
    result = json.loads(proc.stdout)
    print(f"  Files: {result['files_scanned']}, Git metadata records: {result['commits_checked']}")
    if (target / ".git").exists() and not result["commits_checked"]:
        return ["Expected Git history unavailable"]
    return []


def main():
    failed = False
    for title, check in [
        ("References", check_cross_references), ("Paths", check_referenced_paths),
        ("Blank templates", check_framework_schema), ("In-memory compilation", check_python_scripts),
        ("Catalog and release files", check_catalog), ("Evaluation fixtures", check_cases),
        ("Repository scan", run_desensitize_check),
    ]:
        try:
            errors = check()
        except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
            errors = [str(exc)]
        failed |= bool(errors)
        print(f"[{'FAIL' if errors else 'PASS'}] {title}", flush=True)
        for error in errors:
            print(f"  {error}")
    if SOURCE:
        if not (REPO_ROOT / "tests/test_conflux.py").is_file():
            print("[FAIL] Missing repository tests")
            return 1
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", "-m", "unittest", "discover",
                                 "-s", "tests", "-v"], cwd=REPO_ROOT)
        failed |= bool(result.returncode)
    else:
        print("[INFO] Standalone package. Repository regression suite is separate.")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
