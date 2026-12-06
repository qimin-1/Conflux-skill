#!/usr/bin/env python3
"""Cross-Platform Installer & Safe Updater for `working-rules-skill`.

Installs or updates `working-rules-skill` into popular AI coding assistants'
skill directories while:
  - Verifying SHA-256 hashes after every file copy (§14.5)
  - NEVER overwriting an existing populated `user-framework.md`,
    `framework-annotations.md`, or any `*.local.*` private file in the target!

Usage:
    python scripts/install_skill.py --list-targets
    python scripts/install_skill.py --target claude [--dry-run]
    python scripts/install_skill.py --dest ~/.agents/skills/working-rules
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import shutil
import sys
from typing import Dict

SKILL_SRC = pathlib.Path(__file__).resolve().parent.parent

TARGET_MAP: Dict[str, pathlib.Path] = {
    "claude": pathlib.Path.home() / ".claude" / "skills" / "working-rules",
    "codex": pathlib.Path.home() / ".codex" / "skills" / "working-rules",
    "cursor": pathlib.Path.home() / ".cursor" / "skills" / "working-rules",
    "windsurf": pathlib.Path.home() / ".codeium" / "windsurf" / "skills" / "working-rules",
    "antigravity": pathlib.Path.home() / ".agents" / "skills" / "working-rules",
    "qoder": pathlib.Path.home() / ".qoder" / "skills" / "working-rules",
    "zcode": pathlib.Path.home() / ".zcode" / "skills" / "working-rules",
    "agents": pathlib.Path.home() / ".agents" / "skills" / "working-rules",
}

PROTECTED_IF_POPULATED = {"user-framework.md", "framework-annotations.md"}


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_populated(path: pathlib.Path) -> bool:
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.name == "user-framework.md":
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("|") and any(s[1:].lstrip().startswith(k) for k in ("S1", "V1", "P1", "W1", "T1", "G1")):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if len(cells) >= 2 and cells[1] not in ("TBD", "WHEN … → THEN …", ""):
                    return True
    elif path.name == "framework-annotations.md":
        return "Annotations total (current-generation cumulative): 0" not in text
    return False


def install_to(dest: pathlib.Path, dry_run: bool = False) -> int:
    copied = 0
    preserved = 0
    for src_file in sorted(SKILL_SRC.rglob("*")):
        if not src_file.is_file() or "__pycache__" in src_file.parts or src_file.suffix == ".pyc":
            continue
        if src_file.name.endswith((".local.md", ".local.json", ".private.md")):
            continue
        rel = src_file.relative_to(SKILL_SRC)
        dst_file = dest / rel

        if dst_file.exists() and (
            dst_file.name.endswith((".local.md", ".local.json"))
            or (dst_file.name in PROTECTED_IF_POPULATED and is_populated(dst_file))
        ):
            print(f"  [PRESERVE private data] {rel}")
            preserved += 1
            continue

        if dry_run:
            print(f"  [DRY-RUN copy] {rel} -> {dst_file}")
            copied += 1
            continue

        dst_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dst_file)
        if sha256(src_file) != sha256(dst_file):
            print(f"Error: SHA-256 verification failed for {dst_file}", file=sys.stderr)
            return 1
        copied += 1

    mode = "Would copy" if dry_run else "Installed/updated"
    print(f"\n{mode} {copied} file(s) into {dest} (preserved {preserved} existing personal file(s)).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Install or safely update working-rules-skill.")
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
