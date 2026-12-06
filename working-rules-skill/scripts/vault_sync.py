#!/usr/bin/env python3
"""Bidirectional Rule-Vault Compare & Sync Helper (Chapter 14 §14.4).

Compares the active `working-rules-skill` directory against `<SkillVault>` by
SHA-256 content hash over an explicit allowlist of rule files, strictly
quarantining/excluding populated personal framework data, `*.local.*`, and
credential-bearing files.

Usage:
    python scripts/vault_sync.py --vault <path> --status
    python scripts/vault_sync.py --vault <path> --init-or-push   # after reviewing --status
    python scripts/vault_sync.py --vault <path> --pull           # after reviewing --status
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import pathlib
import shutil
import sys
from typing import Dict, List, Set, Tuple

ALLOWED_TOP_FILES: Set[str] = {
    "SKILL.md",
    "README.md",
    "LICENSE",
    "user-framework.md",
    "framework-annotations.md",
}

ALLOWED_SUBDIRS: Set[str] = {
    "references",
    "templates",
    "scripts",
    "hooks",
    "evals",
}

EXCLUDED_NAMES: Set[str] = {
    "DEPLOY_STATUS.md",
    "CHANGELOG_DEV.md",
    ".task-context.md",
    "predictions-ledger.md",
    "user-model.md",
}

EXCLUDED_SUFFIXES = (".local.md", ".local.json", ".private.md", ".private.json", ".pyc")


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def is_populated_personal_file(path: pathlib.Path) -> bool:
    if path.name == "user-framework.md":
        text = path.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("|") and any(s[1:].lstrip().startswith(p) for p in ("S1", "V1", "P1", "W1", "T1", "G1")):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if len(cells) >= 2 and cells[1] not in ("TBD", "WHEN … → THEN …", ""):
                    return True
        # More than template placeholder rows
        data_rows = [
            ln for ln in text.splitlines()
            if ln.strip().startswith("|") and not ln.strip().startswith("| ID") and not ln.strip().startswith("|---")
            and not ln.strip().startswith("| Date") and not ln.strip().startswith("| |")
        ]
        if len(data_rows) > 6:
            return True
    elif path.name == "framework-annotations.md":
        text = path.read_text(encoding="utf-8", errors="replace")
        if "Annotations total (current-generation cumulative): 0" not in text:
            return True
    return False


def collect_allowlisted_files(root: pathlib.Path) -> Tuple[Dict[str, pathlib.Path], List[str]]:
    included: Dict[str, pathlib.Path] = {}
    quarantined: List[str] = []
    if not root.is_dir():
        return included, quarantined

    for p in sorted(root.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts or ".git" in p.parts:
            continue
        rel = p.relative_to(root).as_posix()
        if p.name in EXCLUDED_NAMES or p.name.endswith(EXCLUDED_SUFFIXES):
            quarantined.append(f"{rel} (excluded private/local file)")
            continue
        parts = p.relative_to(root).parts
        if len(parts) == 1:
            if p.name not in ALLOWED_TOP_FILES:
                continue
        else:
            if parts[0] not in ALLOWED_SUBDIRS:
                continue
        if is_populated_personal_file(p):
            quarantined.append(f"{rel} (populated personal framework/annotations — excluded per §14.4)")
            continue
        included[rel] = p
    return included, quarantined


def copy_verified(src: pathlib.Path, dst: pathlib.Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    if sha256_file(src) != sha256_file(dst):
        raise RuntimeError(f"SHA-256 mismatch after copying {src} -> {dst}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare and sync rule package with <SkillVault> (§14.4).")
    parser.add_argument("--source", default=str(pathlib.Path(__file__).resolve().parent.parent), help="Skill package directory")
    parser.add_argument("--vault", required=True, help="Path to <SkillVault> mirror directory")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--status", action="store_true", help="Compare source and vault by SHA-256 without modifying either")
    group.add_argument("--init-or-push", action="store_true", help="Copy new/updated allowlisted files from source to vault")
    group.add_argument("--pull", action="store_true", help="Copy new/updated allowlisted files from vault to source")
    parser.add_argument("--force-overwrite", action="store_true", help="Confirm overwriting differing files after diff review")
    args = parser.parse_args()

    src_root = pathlib.Path(args.source).resolve()
    vault_root = pathlib.Path(args.vault).resolve()
    if "<" in str(vault_root) or ">" in str(vault_root):
        print("Error: resolve placeholder variable <SkillVault> to a real path first (SKILL.md §2).", file=sys.stderr)
        return 1

    src_files, src_quarantined = collect_allowlisted_files(src_root)
    vault_files, vault_quarantined = collect_allowlisted_files(vault_root)

    all_rels = sorted(set(src_files) | set(vault_files))
    only_src = [r for r in all_rels if r in src_files and r not in vault_files]
    only_vault = [r for r in all_rels if r in vault_files and r not in src_files]
    identical: List[str] = []
    differing: List[str] = []
    for r in all_rels:
        if r in src_files and r in vault_files:
            if sha256_file(src_files[r]) == sha256_file(vault_files[r]):
                identical.append(r)
            else:
                differing.append(r)

    print(f"Source : {src_root}")
    print(f"Vault  : {vault_root} ({'exists' if vault_root.is_dir() else 'not yet created'})")
    print(f"Summary: {len(identical)} identical, {len(only_src)} source-only, {len(only_vault)} vault-only, {len(differing)} differing")
    for q in src_quarantined:
        print(f"  [QUARANTINED in source] {q}")
    for q in vault_quarantined:
        print(f"  [QUARANTINED in vault ] {q}")
    for r in only_src:
        print(f"  [+ source only] {r}")
    for r in only_vault:
        print(f"  [+ vault only ] {r}  <-- surface to user before deleting/renaming (§14.4)")
    for r in differing:
        print(f"  [~ differs    ] {r}")
        if args.status:
            s_lines = src_files[r].read_text(encoding="utf-8", errors="replace").splitlines()
            v_lines = vault_files[r].read_text(encoding="utf-8", errors="replace").splitlines()
            diff = list(difflib.unified_diff(v_lines, s_lines, fromfile=f"vault/{r}", tofile=f"source/{r}", lineterm=""))
            for dline in diff[:20]:
                print(f"      {dline}")
            if len(diff) > 20:
                print(f"      ... ({len(diff) - 20} more diff lines)")

    if args.status:
        return 0

    if differing and not args.force_overwrite:
        print(
            "\nRefusing to overwrite differing files without --force-overwrite (review --status diff and confirm per §14.4).",
            file=sys.stderr,
        )
        return 2

    copied = 0
    if args.init_or_push:
        vault_root.mkdir(parents=True, exist_ok=True)
        for r in only_src + differing:
            copy_verified(src_files[r], vault_root / r)
            copied += 1
        print(f"\nSynced {copied} file(s) -> vault (SHA-256 verified). Vault-only files left untouched: {len(only_vault)}.")
    elif args.pull:
        for r in only_vault + differing:
            copy_verified(vault_files[r], src_root / r)
            copied += 1
        print(f"\nSynced {copied} file(s) -> source (SHA-256 verified). Source-only files left untouched: {len(only_src)}.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
