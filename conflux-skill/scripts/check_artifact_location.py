#!/usr/bin/env python3
"""Artifact-containment helper for core rule C22 / Chapter 10 §10.6.

Two modes:
  1. Path check (also usable as a PreToolUse hook for file-write tools):
       python scripts/check_artifact_location.py --path <file> [--home <dir>]
     Warns/blocks when a planned write targets a common dumping ground
     (Desktop root, home root, Downloads, temp, drive root) or falls outside
     the declared home folder.
     Repeat --path for a batch. Use --allow-file for one named exception.
      Hooks accept file and output fields. In strict mode unknown or unscoped paths block.
  2. Stray sweep (end-of-task check):
       python scripts/check_artifact_location.py --sweep [--since-minutes 120]
     Lists files/folders created or modified recently directly inside the
     dumping grounds. Only task records can establish which items belong to this task.

Exit codes: 0 = allowed or advisory, 2 = rejected. Use --strict for enforcement.
Environment: set ARTIFACT_HOME to the resolved home folder to enable the
"outside home" check in hook mode. Paths in ARTIFACT_ALLOW (os.pathsep-separated)
are always allowed (explicit user locations, mandated install/config paths).
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import tempfile
import time
from typing import Iterable, List, Optional

HOME = pathlib.Path.home()


def dumping_grounds() -> List[pathlib.Path]:
    grounds = {
        HOME,
        HOME / "Desktop",
        HOME / "Downloads",
        pathlib.Path(tempfile.gettempdir()),
    }
    onedrive = os.environ.get("OneDrive")
    if onedrive:
        grounds.add(pathlib.Path(onedrive) / "Desktop")
    for extra in os.environ.get("ARTIFACT_DUMPING_GROUNDS", "").split(os.pathsep):
        if extra.strip():
            grounds.add(pathlib.Path(extra.strip()))
    return [g.resolve() for g in grounds if g.exists()]


def _resolve(p: str) -> pathlib.Path:
    return pathlib.Path(os.path.expandvars(os.path.expanduser(p))).resolve()


def _is_within(child: pathlib.Path, parent: pathlib.Path) -> bool:
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def allowed_roots(cli_allow: Iterable[str]) -> List[pathlib.Path]:
    roots = [_resolve(a) for a in cli_allow if a.strip()]
    for a in os.environ.get("ARTIFACT_ALLOW", "").split(os.pathsep):
        if a.strip():
            roots.append(_resolve(a.strip()))
    return roots


def decide_path(target: str, home: Optional[str], allow: List[pathlib.Path]) -> dict:
    if not target or not target.strip():
        return {"status": "unknown", "reasons": ["No target path available"]}
    if not home and not pathlib.Path(os.path.expandvars(os.path.expanduser(target))).is_absolute():
        return {"status": "unknown", "reasons": ["Relative path has no declared base"]}
    expanded = pathlib.Path(os.path.expandvars(os.path.expanduser(target)))
    p = (_resolve(home) / expanded).resolve() if home else expanded.resolve()
    if any(_is_within(p, a) for a in allow):
        return {"status": "allowed", "reasons": ["Explicit exception"]}
    problems = []
    if p.parent == pathlib.Path(p.anchor):
        problems.append(f"Write to a drive root: {p}")
    if any(p.parent == g for g in dumping_grounds()):
        problems.append(f"Write directly into a dumping ground: {p}")
    if home and not _is_within(p, _resolve(home)):
        problems.append(f"Write outside the declared home: {p}")
    if problems:
        return {"status": "blocked", "reasons": problems}
    if not home:
        return {"status": "unconfigured", "reasons": ["ARTIFACT_HOME missing. Only common locations checked."]}
    return {"status": "allowed", "reasons": []}


def check_path(target: str, home: Optional[str], allow: List[pathlib.Path]) -> List[str]:
    result = decide_path(target, home, allow)
    return result["reasons"] if result["status"] == "blocked" else []


def sweep(since_minutes: int) -> List[str]:
    cutoff = time.time() - since_minutes * 60
    hits: List[str] = []
    for g in dumping_grounds():
        try:
            entries = list(g.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.name.startswith(".") or entry.name.lower() in {"desktop.ini", "thumbs.db"}:
                continue
            try:
                st = entry.stat()
            except OSError:
                continue
            created = max(getattr(st, "st_birthtime", 0) or 0, st.st_ctime if os.name == "nt" else 0)
            stamp = max(created, st.st_mtime)
            if stamp >= cutoff:
                kind = "dir " if entry.is_dir() else "file"
                when = time.strftime("%Y-%m-%d %H:%M", time.localtime(stamp))
                hits.append(f"[{kind}] {when}  {entry}")
    return sorted(hits)


def extract_paths_from_payload(payload: dict) -> list[str]:
    """Accept explicit output fields first. Never interpret a shell string as a path."""
    item = payload.get("tool_input", payload.get("input", payload))
    if not isinstance(item, dict):
        return []
    output_keys = ("output_path", "output_dir", "save_path", "destination_path", "download_path",
                   "screenshot_path", "output_paths", "outputs")
    write_keys = ("file_path", "path", "TargetFile", "Path", "filename", "notebook_path",
                  "file_paths", "paths")
    keys = output_keys if any(key in item for key in output_keys) else write_keys
    paths = []
    for key in keys:
        if key not in item:
            continue
        val = item[key]
        values = val if isinstance(val, list) else [val]
        for entry in values or [None]:
            if isinstance(entry, dict):
                paths.extend(extract_paths_from_payload(entry) or [""])
            else:
                paths.append(entry if isinstance(entry, str) else "")
    return paths


def extract_path_from_payload(payload: dict) -> str:
    """Compatibility helper for single-path integrations."""
    return next(iter(extract_paths_from_payload(payload)), "")


def task_home(home: Optional[str], task_file: Optional[str]) -> Optional[str]:
    if task_file:
        task = json.loads(pathlib.Path(task_file).read_text(encoding="utf-8-sig"))
        if not isinstance(task, dict):
            raise ValueError("Expected a task object")
        if task.get("read_only") is True:
            raise ValueError("This task is read-only")
        home = home or task.get("artifact_home")
    if home is None:
        return None
    if not isinstance(home, str) or not home.strip():
        raise ValueError("Expected a non-empty artifact home")
    if not pathlib.Path(os.path.expandvars(os.path.expanduser(home))).is_absolute():
        raise ValueError("Use an absolute task home")
    return str(_resolve(home))


def evaluate_paths(targets: list[str], home: Optional[str], allow: List[pathlib.Path],
                   *, allow_files=(), cwd=None) -> dict:
    """Preserve every verdict. A destination exception never changes the batch root."""
    items = []
    for target in targets or [""]:
        value = os.path.expandvars(os.path.expanduser(target))
        if cwd and value.strip() and not pathlib.Path(value).is_absolute():
            value = str(_resolve(cwd) / value) if pathlib.Path(cwd).is_absolute() else ""
        if value.strip() and (home or pathlib.Path(value).is_absolute()):
            resolved = (_resolve(home) / value).resolve() if home else _resolve(value)
            value = str(resolved)
        if value.strip() and pathlib.Path(value) in allow_files:
            decision = {"status": "allowed", "reasons": ["Explicit file destination"]}
        else:
            decision = decide_path(value, home, allow)
        items.append({"path": value, **decision})
    order = ("blocked", "unknown", "unconfigured", "allowed")
    status = next(k for k in order if any(item["status"] == k for item in items))
    return {"status": status, "reasons": [r for item in items for r in item["reasons"]],
            "paths": items}

def main() -> int:
    ap = argparse.ArgumentParser(description="C22 artifact-containment checks (§10.6).")
    ap.add_argument("--path", action="append", help="Planned path, repeat for every output")
    ap.add_argument("--task", default=os.environ.get("CONFLUX_TASK"), help="Trusted current task JSON")
    ap.add_argument("--allow-file", action="append", default=[], help="Exact absolute file exception for this call")
    ap.add_argument("--home", help="Confirmed working folder for this task")
    ap.add_argument("--allow", action="append", default=[], help="Extra always-allowed root (repeatable)")
    ap.add_argument("--sweep", action="store_true", help="List recent items in dumping grounds")
    ap.add_argument("--since-minutes", type=int, default=120, help="Sweep window in minutes (default 120)")
    ap.add_argument("--warn-only", action="store_true", help="Report but always exit 0")
    ap.add_argument("--strict", action="store_true", help="Require an explicit scope and known path")
    ap.add_argument("--json", action="store_true", help="Report the path decision as JSON")
    args = ap.parse_args()

    allow = allowed_roots(args.allow)

    if args.sweep:
        hits = sweep(args.since_minutes)
        if hits:
            print(f"[C22 stray sweep] {len(hits)} recent item(s) in dumping grounds (last {args.since_minutes} min):")
            for h in hits:
                print("  " + h)
            print("Recent candidates only. Confirm ownership with task records before acting.")
            return 0 if args.warn_only else 2
        print(f"[C22 stray sweep] Clean: nothing new in dumping grounds in the last {args.since_minutes} min.")
        return 0

    targets = args.path
    cwd = None
    if targets is None:
        if sys.stdin.isatty():
            ap.print_help()
            return 1
        try:
            payload = json.loads(sys.stdin.read())
        except json.JSONDecodeError:
            payload = {}
        targets = extract_paths_from_payload(payload) if isinstance(payload, dict) else []
        if isinstance(payload, dict) and isinstance(payload.get("cwd"), str):
            cwd = payload["cwd"]
    try:
        scope = str(_resolve(args.home)) if args.home and args.home.strip() else os.environ.get("ARTIFACT_HOME")
        home = task_home(scope, args.task)
        files = []
        for name in args.allow_file:
            if not pathlib.Path(name).is_absolute():
                raise ValueError("Use an absolute file exception")
            path = _resolve(name)
            if path.is_dir():
                raise ValueError("A file exception cannot name a directory")
            files.append(path)
        result = evaluate_paths(targets, home, allow, allow_files=files, cwd=cwd)
    except (ValueError, OSError, RuntimeError) as exc:
        result = {"status": "blocked", "reasons": [str(exc)], "paths": []}
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    elif result["status"] != "allowed":
        print(f"[C22 {result['status']}] " + " ".join(result["reasons"]), file=sys.stderr)
    rejected = result["status"] == "blocked" or (args.strict and result["status"] != "allowed")
    return 2 if rejected and not args.warn_only else 0

if __name__ == "__main__":
    sys.exit(main())
