#!/usr/bin/env python3
"""Deterministic Stop / Pre-Output Gate Validator (Section 6 Hard Hook).

Checks the AI's final reply text for mandatory structural blocks:
  - C16 numbered prediction table + number-reply hint line (always required)
  - C21 self-decided list (when --dev-turn or code modifications detected)
  - §17.7 Engineering state line (when --tool-or-product is set)

Supports two invocation modes:
  1. Platform Stop Hook JSON via stdin (Claude Code / Cursor compatible):
     Reads JSON payload; guards `stop_hook_active` to avoid infinite loops;
     blocks via exit code 2 + stderr message when a required gate is missing.
  2. Standalone CLI:
     python scripts/check_output_gates.py --file reply.md [--dev-turn] [--tool-or-product]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from typing import List

PREDICTION_HEADER_RE = re.compile(
    r"\|\s*(?:事项|Item|#)\s*\|\s*(?:置信度|Confidence)\s*\|\s*(?:内容|Action|Next\s*Step)\s*\|",
    re.IGNORECASE,
)
PREDICTION_ROW_RE = re.compile(r"^\|\s*[1-5]\s*\|", re.MULTILINE)
NO_PREDICTION_PLACEHOLDER_RE = re.compile(
    r"no predictions pending|暂无待预测|无合理后续",
    re.IGNORECASE,
)
REPLY_HINT_RE = re.compile(
    r"(?:直接回复|回复上面的数字|回复对应数字|数字编号|reply with the (?:item )?number|type the number)",
    re.IGNORECASE,
)
SELF_DECIDED_RE = re.compile(
    r"(?:自决清单|self-decided|no self-decided decisions|本次无自决)",
    re.IGNORECASE,
)
ENGINEERING_STATE_RE = re.compile(
    r"(?:Engineering state\s*\[|工程状态\s*\[)",
    re.IGNORECASE,
)


def evaluate_reply(text: str, dev_turn: bool = False, tool_or_product: bool = False) -> List[str]:
    missing: List[str] = []
    if not text.strip():
        return ["Empty reply text"]

    has_pred_table = bool(PREDICTION_HEADER_RE.search(text) and PREDICTION_ROW_RE.search(text))
    has_placeholder = bool(NO_PREDICTION_PLACEHOLDER_RE.search(text))
    if not (has_pred_table or has_placeholder):
        missing.append(
            "C16 numbered prediction table missing (expected 3-column table `| 事项/Item | 置信度/Confidence | 内容/Action |` with rows numbered 1..5)"
        )
    if has_pred_table and not REPLY_HINT_RE.search(text):
        missing.append(
            "C16 standing number-reply hint line missing at the end of the prediction table"
        )

    if dev_turn and not SELF_DECIDED_RE.search(text):
        missing.append(
            "C21 Self-decided list missing on development turn (include the list or 'no self-decided decisions this time')"
        )

    if tool_or_product and not ENGINEERING_STATE_RE.search(text):
        missing.append(
            "§17.7 Engineering state block missing on Tool/Product development turn (`Engineering state [Tool|Product tier]: ...`)"
        )

    return missing


def extract_text_from_hook_payload(payload: dict) -> str:
    for key in ("last_assistant_message", "assistant_message", "response", "text", "output"):
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            return val
    transcript_path = payload.get("transcript_path")
    if isinstance(transcript_path, str) and pathlib.Path(transcript_path).is_file():
        lines = pathlib.Path(transcript_path).read_text(encoding="utf-8", errors="replace").splitlines()
        for raw in reversed(lines):
            try:
                entry = json.loads(raw)
            except json.JSONDecodeError:
                continue
            role = entry.get("role") or entry.get("message", {}).get("role")
            if role == "assistant":
                content = entry.get("content") or entry.get("message", {}).get("content")
                if isinstance(content, str):
                    return content
                if isinstance(content, list):
                    texts = [
                        part.get("text", "")
                        for part in content
                        if isinstance(part, dict) and part.get("type") == "text"
                    ]
                    joined = "\n".join(t for t in texts if t)
                    if joined.strip():
                        return joined
    return ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Pre-Output gates on assistant reply.")
    parser.add_argument("--file", help="Path to file containing assistant reply text")
    parser.add_argument("--text", help="Inline assistant reply text")
    parser.add_argument("--dev-turn", action="store_true", help="Require C21 self-decided list")
    parser.add_argument("--tool-or-product", action="store_true", help="Require §17.7 Engineering state block")
    args = parser.parse_args()

    if args.file:
        reply_text = pathlib.Path(args.file).read_text(encoding="utf-8")
    elif args.text is not None:
        reply_text = args.text
    elif not sys.stdin.isatty():
        raw_stdin = sys.stdin.read()
        if not raw_stdin.strip():
            return 0
        try:
            payload = json.loads(raw_stdin)
        except json.JSONDecodeError:
            reply_text = raw_stdin
        else:
            if isinstance(payload, dict) and payload.get("stop_hook_active"):
                # Prevent infinite re-prompt loops if already triggered once
                return 0
            reply_text = extract_text_from_hook_payload(payload) if isinstance(payload, dict) else ""
            if not reply_text:
                return 0
    else:
        parser.print_help()
        return 1

    missing = evaluate_reply(reply_text, dev_turn=args.dev_turn, tool_or_product=args.tool_or_product)
    if missing:
        msg = "Pre-Output Gate Check FAILED — remedy before finishing:\n" + "\n".join(f"  - {m}" for m in missing)
        print(msg, file=sys.stderr)
        return 2

    print("Pre-Output Gate Check PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
