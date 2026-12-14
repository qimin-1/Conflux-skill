"""Conflux Stop adapter. Formatting and observed task outcomes are independent."""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys
from typing import List

sys.dont_write_bytecode = True

from task_state import MODES, check_task, evaluate, read_text

HEADER = re.compile(r"\|\s*(事项|Item|#)\s*\|\s*(置信度|Confidence)\s*\|\s*(内容|Action|Next Step)\s*\|", re.I)
HINT = re.compile(r"(?:直接回复|回复上面的数字|回复对应数字|数字编号|reply with the (?:item )?number|type the number)", re.I)
EMPTY = re.compile(r"no predictions pending|暂无待预测|无合理后续", re.I)
DECISIONS = re.compile(r"自决清单|self-decided|本次无自决", re.I)
ENGINEERING = re.compile(r"(?:Engineering state|工程状态)\s*\[", re.I)


def prediction_errors(text):
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    headers = [i for i, line in enumerate(lines) if HEADER.fullmatch(line)]
    if not headers or not HINT.search(lines[-1]) or lines[-1].startswith("|"):
        return ["C14 needs a final table and reply hint"]
    i = headers[-1]
    tail = lines[i+1:-1]
    if not tail or not re.fullmatch(r"\|(?:\s*:?-{3,}:?\s*\|){3}", tail[0]):
        return ["C14 invalid table separator"]
    rows = tail[1:]
    if not 1 <= len(rows) <= 5:
        return ["C14 expected 2-5 rows or one placeholder"]
    for n, row in enumerate(rows, 1):
        cells = [s.strip() for s in re.split(r"(?<!\\)\|", row)]
        if len(cells) != 5 or cells[0] or cells[-1] or cells[1] != str(n) or not all(cells[2:4]):
            return ["C14 expected sequential, unique three-column rows"]
        if bool(EMPTY.search(cells[3])) != (len(rows) == 1):
            return ["C14 one row is reserved for the placeholder"]
    return []


def invalid_constant(value):
    raise ValueError(value)


def evaluate_reply(text: str, dev_turn: bool = False, tool_or_product: bool = False,
                   mode: str = "public") -> List[str]:
    if not text.strip():
        return ["Empty reply text"]
    if mode not in MODES:
        return ["Unknown output mode"]
    if mode == "json":
        try:
            json.loads(text, parse_constant=invalid_constant)
        except ValueError:
            return ["Expected raw JSON"]
        return []
    if mode == "patch":
        return [] if text.startswith(("diff --git ", "--- ", "*** Begin Patch")) else ["Expected raw patch"]
    if mode == "exact":
        return []  # Host owns the exact schema or literal comparison.
    errors = prediction_errors(text) if mode == "full" else []
    if (dev_turn or tool_or_product) and not DECISIONS.search(text):
        errors.append("C19 Self-decided list missing")
    if tool_or_product and not ENGINEERING.search(text):
        errors.append("§17.7 Engineering state missing")
    return errors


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
            if not isinstance(entry, dict):
                continue
            nested = entry.get("message")
            nested = nested if isinstance(nested, dict) else {}
            role = entry.get("role") or nested.get("role")
            if role == "assistant":
                content = entry.get("content") or nested.get("content")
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
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--file")
    src.add_argument("--text")
    parser.add_argument("--mode", choices=MODES)
    parser.add_argument("--task", default=os.getenv("CONFLUX_TASK"))
    parser.add_argument("--observations", default=os.getenv("CONFLUX_OBSERVATIONS"))
    parser.add_argument("--require-pass", action="store_true")
    parser.add_argument("--dev-turn", action="store_true")
    parser.add_argument("--tool-or-product", action="store_true")
    parser.add_argument("--json", action="store_true", help="Machine-readable check result")
    args = parser.parse_args()
    try:
        if args.file:
            text = read_text(args.file)
        elif args.text is not None:
            text = args.text
        else:
            if sys.stdin.isatty():
                parser.print_help()
                return 1
            raw = sys.stdin.read()
            try:
                payload = json.loads(raw)
            except ValueError:
                text = raw
            else:
                if isinstance(payload, dict) and payload.get("stop_hook_active"):
                    print("Stop re-entry: skipped", file=sys.stderr)
                    return 0
                text = extract_text_from_hook_payload(payload) if isinstance(payload, dict) else ""
            if not text:
                print("No reply available: not evaluated", file=sys.stderr)
                return 2 if args.require_pass else 0
        task = check_task(json.loads(read_text(args.task))) if args.task else None
        mode = args.mode or os.getenv("CONFLUX_MODE") or (task["mode"] if task else "public")
        dev = args.dev_turn or bool(task and task["changed"])
        tool = args.tool_or_product or bool(task and task["changed"] and task["tier"] in ("tool", "product"))
        errors = evaluate_reply(text, dev, tool, mode)
        if args.observations and not task:
            raise ValueError("Observations require a task")
        checks = evaluate(task, json.loads(read_text(args.observations)) if args.observations else []) if task else {
            "evidence": "not_configured", "results": {}}
        if any(v in ("stale", "unverified", "mismatch") for v in checks["results"].values()):
            errors.append("Recorded outcome lacks current matching evidence")
        if args.require_pass and checks["evidence"] != "matched":
            errors.append("Current passing evidence required")
        result = {"mode": mode, "errors": errors, **checks}
        if args.json:
            print(json.dumps(result, ensure_ascii=False))
        elif errors:
            print("\n".join(errors), file=sys.stderr)
        else:
            print(f"Reply format accepted ({mode}). Evidence: {checks['evidence']}.")
        return 2 if errors else 0
    except (OSError, ValueError, AttributeError) as exc:
        print(f"Cannot evaluate: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
