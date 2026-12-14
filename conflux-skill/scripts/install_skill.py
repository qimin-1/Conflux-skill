#!/usr/bin/env python3
"""Cross-Platform Installer & Safe Updater for `conflux-skill`.

Installs or updates `conflux-skill` into popular AI coding assistants'
skill directories while:
  - Verifying SHA-256 hashes after every file copy (§14.5)
  - NEVER overwriting an existing populated `user-framework.md`,
    `framework-annotations.md`, or any `*.local.*` private file in the target!

Usage:
    python scripts/install_skill.py --list-targets
    python scripts/install_skill.py --target claude [--dry-run]
    python scripts/install_skill.py --dest ~/.agents/skills/Conflux-skill
"""
from __future__ import annotations

import argparse
import pathlib
import sys
from typing import Dict

SKILL_SRC = pathlib.Path(__file__).resolve().parent.parent

TARGET_MAP: Dict[str, pathlib.Path] = {
    "claude": pathlib.Path.home() / ".claude" / "skills" / "Conflux-skill",
    "codex": pathlib.Path.home() / ".codex" / "skills" / "Conflux-skill",
    "cursor": pathlib.Path.home() / ".cursor" / "skills" / "Conflux-skill",
    "windsurf": pathlib.Path.home() / ".codeium" / "windsurf" / "skills" / "Conflux-skill",
    "antigravity": pathlib.Path.home() / ".agents" / "skills" / "Conflux-skill",
    "qoder": pathlib.Path.home() / ".qoder" / "skills" / "Conflux-skill",
    "zcode": pathlib.Path.home() / ".zcode" / "skills" / "Conflux-skill",
    "agents": pathlib.Path.home() / ".agents" / "skills" / "Conflux-skill",
}

sys.dont_write_bytecode = True

from distribution import TEMPLATES, apply_change, blank_template, plan, sha256_file

PROTECTED_IF_POPULATED = set(TEMPLATES)
sha256 = sha256_file


def is_populated(path: pathlib.Path) -> bool:
    return path.name in TEMPLATES and path.is_file() and not blank_template(path.name, path.read_bytes())


def install_to(dest: pathlib.Path, dry_run: bool = False) -> int:
    try:
        dest = dest.expanduser().resolve()
        changes = plan(SKILL_SRC, dest, install=True)
        copies = [c for c in changes if c.action in ("add", "update")]
        preserved = [c for c in changes if c.action == "preserve"]
        for c in preserved:
            print(f"  [PRESERVE] {c.rel} ({c.source.state} / {c.target.state})")
        problems = [c for c in changes if c.action in ("blocked", "incomplete")]
        if problems:
            for c in problems:
                print(f"  [{c.action}] {c.rel}", file=sys.stderr)
            return 2
        for c in copies:
            if dry_run:
                print(f"  [DRY-RUN {c.action}] {c.rel} -> {dest / c.rel}")
            else:
                apply_change(SKILL_SRC, dest, c)
        print(f"{'Would copy' if dry_run else 'Copied'} {len(copies)} files to {dest}. "
              f"Preserved {len(preserved)}. No unlisted files copied.")
        return 0
    except (OSError, ValueError) as err:
        print(f"Install stopped: {err}", file=sys.stderr)
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Install or safely update conflux-skill.")
    parser.add_argument("--list-targets", action="store_true", help="List built-in platform target directories")
    parser.add_argument("--target", choices=sorted(TARGET_MAP.keys()), help="Platform preset name")
    parser.add_argument("--dest", help="Custom destination directory path")
    parser.add_argument("--dry-run", action="store_true", help="Preview file operations without writing")
    args = parser.parse_args()

    if args.list_targets:
        for k, v in TARGET_MAP.items():
            print(f"  {k:12s} -> {v}")
        return 0

    if not args.target and not args.dest:
        parser.print_help()
        return 1

    dest = pathlib.Path(args.dest).expanduser().resolve() if args.dest else TARGET_MAP[args.target]
    return install_to(dest, dry_run=args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
