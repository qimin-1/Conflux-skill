#!/usr/bin/env python3
"""Deterministic PreToolUse Dangerous-Command Guard (C9 / Chapter 9 / §10.3).

Inspects a proposed shell command before execution and blocks high-risk,
irreversible, lockout-prone, or unverified-publication commands so the agent
investigates first and obtains explicit user confirmation.

Supports:
  1. Platform PreToolUse JSON via stdin (e.g. Claude Code Bash hook)
  2. Standalone CLI: python scripts/guard_dangerous_cmd.py --cmd "rm -rf build"
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from typing import List, Tuple

HIGH_RISK_RULES: List[Tuple[str, re.Pattern[str], str]] = [
    (
        "C9 / §9.3 Blind Recursive Deletion",
        re.compile(r"\b(?:rm\s+-[a-zA-Z]*r[a-zA-Z]*f|Remove-Item\b[^\n]*-Recurse[^\n]*-Force)\b", re.IGNORECASE),
        "Inspect target contents first (`ls`/`Get-ChildItem`), state impact & reversibility, and obtain user confirmation (C9).",
    ),
    (
        "C9 / §9.3 Process Termination",
        re.compile(r"\b(?:pkill|killall|kill\s+-9|Stop-Process\b[^\n]*-Force|taskkill\s+/F)\b", re.IGNORECASE),
        "Identify process owner/project first (`ps aux` / `Get-Process`) and confirm no sibling project is affected (§9.3).",
    ),
    (
        "§9.15 Server Lockout Risk (Firewall / SSH / Fail2ban)",
        re.compile(
            r"\b(?:ufw\s+(?:enable|deny|reject)|iptables\s+-[ADIFP]|systemctl\s+(?:restart|stop|disable)\s+(?:ssh|sshd|fail2ban))\b|/etc/ssh/sshd_config",
            re.IGNORECASE,
        ),
        "Secure and verify an escape route FIRST (confirm actual SSH port / whitelist IP) and obtain per-action user confirmation (§9.15).",
    ),
    (
        "§17.5.4 / §10.3.5 Destructive or Public Git Operation",
        re.compile(r"\bgit\s+(?:push\b[^\n]*--force|push\s+-f\b|reset\s+--hard|clean\s+-[a-zA-Z]*f)\b", re.IGNORECASE),
        "Destructive Git rewrite/clean requires explicit user confirmation (C9 / §17.5.4).",
    ),
    (
        "§10.3.5 / §17.5.4 Remote Git Push Gate",
        re.compile(r"\bgit\s+push\b", re.IGNORECASE),
        "Ensure `scripts/desensitize_scan.py` passed, blast-radius report was delivered, and explicit confirmation for THIS push exists (§10.3.5).",
    ),
    (
        "Appendix D Destructive Database DDL",
        re.compile(r"\b(?:DROP\s+(?:TABLE|DATABASE|COLUMN)|TRUNCATE\s+TABLE)\b", re.IGNORECASE),
        "Verify recoverable backup + rollback migration + non-production/confirmed target before destructive DDL (Chapter 9 Appendix D).",
    ),
]


def inspect_command(cmd: str) -> List[Tuple[str, str]]:
    hits: List[Tuple[str, str]] = []
    for rule_name, pattern, guidance in HIGH_RISK_RULES:
        if pattern.search(cmd):
            hits.append((rule_name, guidance))
    return hits


def extract_command_from_payload(payload: dict) -> str:
    tool_input = payload.get("tool_input") or payload.get("input") or {}
    if isinstance(tool_input, dict):
        for key in ("command", "CommandLine", "cmd", "script"):
            val = tool_input.get(key)
            if isinstance(val, str):
                return val
    return ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a shell command against C9 / Chapter 9 / §10.3 safety gates.")
    parser.add_argument("--cmd", help="Shell command string to inspect")
    parser.add_argument("--warn-only", action="store_true", help="Print warning to stderr but exit 0")
    args = parser.parse_args()

    if args.cmd is not None:
        command_str = args.cmd
    elif not sys.stdin.isatty():
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            command_str = raw
        else:
            command_str = extract_command_from_payload(payload) if isinstance(payload, dict) else ""
    else:
        parser.print_help()
        return 1

    if not command_str.strip():
        return 0

    hits = inspect_command(command_str)
    if not hits:
        return 0

    lines = ["[Working-Rules PreToolUse Guard] High-risk command detected:"]
    for rule_name, guidance in hits:
        lines.append(f"  - {rule_name}: {guidance}")
    print("\n".join(lines), file=sys.stderr)
    return 0 if args.warn_only else 2


if __name__ == "__main__":
    sys.exit(main())
