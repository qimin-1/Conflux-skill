"""Conflux rule vault. Review --status before --init-or-push or --pull."""
from __future__ import annotations

import argparse
import difflib
import pathlib
import sys
from collections import Counter

sys.dont_write_bytecode = True

from distribution import TEMPLATES, apply_change, blank_template, plan, sha256_file


def is_populated_personal_file(path: pathlib.Path) -> bool:
    return path.name in TEMPLATES and not blank_template(path.name, path.read_bytes())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(pathlib.Path(__file__).resolve().parent.parent))
    parser.add_argument("--vault", required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--status", action="store_true", help="Read-only comparison, source -> vault")
    group.add_argument("--init-or-push", action="store_true", help="Copy source -> vault")
    group.add_argument("--pull", action="store_true", help="Copy vault -> source")
    parser.add_argument("--dry-run", action="store_true", help="Preview the selected direction")
    parser.add_argument("--force-overwrite", action="store_true", help="Approve ordinary conflicts only")
    args = parser.parse_args()
    try:
        src, dst = [pathlib.Path(s).expanduser().resolve() for s in (args.source, args.vault)]
        if args.pull:
            src, dst = dst, src
        if not src.is_dir() or not (src / "SKILL.md").is_file():
            raise ValueError("Missing source package or SKILL.md")
        ops = plan(src, dst)
        counts = Counter(c.action for c in ops)
        print(f"{src} -> {dst}")
        print("Summary:", dict(counts))
        for c in ops:
            if c.action in ("same", "absent"):
                continue
            print(f"[{c.action}] {c.rel} ({c.source.state} / {c.target.state})")
            if args.status and c.action == "conflict":
                before, after = [(d / c.rel).read_text(encoding="utf-8", errors="replace").splitlines()
                                 for d in (dst, src)]
                for line in difflib.unified_diff(before, after, "vault", "source", lineterm=""):
                    print(line)
        if counts["blocked"]:
            print("Unreadable or linked path. No writes.", file=sys.stderr)
            return 2
        if args.status or args.dry_run:
            return 0
        if counts["conflict"] and not args.force_overwrite:
            print("Review --status before --force-overwrite. No writes.", file=sys.stderr)
            return 2
        for c in ops:
            if c.action in ("add", "conflict"):
                apply_change(src, dst, c, force=args.force_overwrite)
        print(f"Copied and verified {counts['add'] + counts['conflict']} files. "
              "Protected and target-only paths left untouched.")
        return 0
    except (OSError, ValueError) as err:
        print(f"Sync stopped: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
