#!/usr/bin/env python3
"""Artifact-containment helper for core rule C22 / Chapter 10 §10.6.

Two modes:
  1. Path check (also usable as a PreToolUse hook for file-write tools):
       python scripts/check_artifact_location.py --path <file> [--home <dir>]
     Warns/blocks when a planned write targets a common dumping ground
     (Desktop root, home root, Downloads, temp, drive root) or falls outside
     the declared home folder.
     As a hook it reads the platform JSON payload from stdin and inspects
     `tool_input.file_path` / `path`.
  2. Stray sweep (end-of-task check):
       python scripts/check_artifact_location.py --sweep [--since-minutes 120]
     Lists files/folders created or modified recently directly inside the
     dumping grounds so stray outputs can be moved into the task's home.

Exit codes: 0 = OK, 2 = violation found (blocks in hook mode unless --warn-only).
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


def check_path(target: str, home: Optional[str], allow: List[pathlib.Path]) -> List[str]:
    p = _resolve(target)
    if any(_is_within(p, a) for a in allow):
        return []
    problems: List[str] = []
    parent = p.parent
    if parent == pathlib.Path(p.anchor):
        problems.append(f"Write to a drive root: {p}")
    for g in dumping_grounds():
        if parent == g:
            problems.append(f"Write directly into a dumping ground ({g}): {p}")
    if home:
        h = _resolve(home)
        if not _is_within(p, h):
            problems.append(f"Write outside the declared home ({h}): {p}")
    return problems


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


def extract_path_from_payload(payload: dict) -> str:
    tool_input = payload.get("tool_input") or payload.get("input") or {}
    if isinstance(tool_input, dict):
        for key in ("file_path", "path", "TargetFile", "Path", "filename"):
            val = tool_input.get(key)
            if isinstance(val, str) and val.strip():
                return val
    return ""


def main() -> int:
    ap = argparse.ArgumentParser(description="C22 artifact-containment checks (§10.6).")
    ap.add_argument("--path", help="Planned file path to check")
    ap.add_argument("--home", default=os.environ.get("ARTIFACT_HOME"), help="Resolved home folder for this task")
    ap.add_argument("--allow", action="append", default=[], help="Extra always-allowed root (repeatable)")
    ap.add_argument("--sweep", action="store_true", help="List recent items in dumping grounds")
    ap.add_argument("--since-minutes", type=int, default=120, help="Sweep window in minutes (default 120)")
    ap.add_argument("--warn-only", action="store_true", help="Report but always exit 0")
    args = ap.parse_args()

    allow = allowed_roots(args.allow)

    if args.sweep:
        hits = sweep(args.since_minutes)
        if hits:
            print(f"[C22 stray sweep] {len(hits)} recent item(s) in dumping grounds (last {args.since_minutes} min):")
            for h in hits:
                print("  " + h)
            print("Move AI-created items into the task's home; leave the user's own files untouched (C9).")
            return 0 if args.warn_only else 2
        print(f"[C22 stray sweep] Clean: nothing new in dumping grounds in the last {args.since_minutes} min.")
        return 0

    target = args.path
    if target is None:
        if sys.stdin.isatty():
            ap.print_help()
            return 1
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            return 0
        target = extract_path_from_payload(payload) if isinstance(payload, dict) else ""
        if not target:
            return 0

    problems = check_path(target, args.home, allow)
    if not problems:
        return 0
    print("[C22 Artifact containment] Planned write is outside the task's home:", file=sys.stderr)
    for pr in problems:
        print("  - " + pr, file=sys.stderr)
    print(
        "  Write it inside the project / the one task folder (or the user's explicit path) instead (§10.6).",
        file=sys.stderr,
    )
    return 0 if args.warn_only else 2


if __name__ == "__main__":
    sys.exit(main())
