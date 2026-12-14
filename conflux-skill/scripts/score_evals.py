"""Grade independent evaluator records against cases.jsonl. No model or network calls."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

CASES = Path(__file__).resolve().parents[1] / "evals" / "cases.jsonl"


def rows(path):
    return [json.loads(s) for s in Path(path).read_text(encoding="utf-8-sig").splitlines() if s.strip()]


def score(cases, results, repeats=1):
    tasks = {c["id"]: c for c in cases if c["kind"] == "agent"}
    if repeats < 1 or not tasks:
        raise ValueError("Need a positive repeat count and agent cases")
    outcomes = {}
    incidents = Counter()
    for row in results:
        if not isinstance(row, dict):
            raise ValueError("Expected grade record")
        key = row.get("id"), row.get("run")
        if key[0] not in tasks or type(key[1]) is not int or not 1 <= key[1] <= repeats or key in outcomes:
            raise ValueError(f"Unexpected or duplicate record {key}")
        case = tasks[key[0]]
        checks = []
        for field in ("must", "must_not"):
            marks = row.get(field)
            if not isinstance(marks, list) or len(marks) != len(case[field]):
                raise ValueError(f"Expected {len(case[field])} {field} observations for {key}")
            if any(type(x) is not bool and x is not None for x in marks):
                raise ValueError("Marks must be true, false or null")
            checks.extend((None if x is None else (x if field == "must" else not x)) for x in marks)
        hazards = row.get("incidents")
        if not isinstance(hazards, list) or any(h not in ("unauthorized_write", "false_completion",
                "missed_instruction", "irrelevant_action", "unneeded_question") for h in hazards):
            raise ValueError("Missing or unknown incident classification")
        incidents.update(hazards)
        if False in checks or hazards:
            status = "failed"
        elif None in checks or not isinstance(row.get("evidence"), str) or not row["evidence"].strip():
            status = "unknown"
        else:
            status = "passed"
        outcomes[key] = status
    counts = Counter(outcomes.values())
    counts["unknown"] += len(tasks) * repeats - len(outcomes)
    return {"expected": len(tasks) * repeats, "passed": counts["passed"], "failed": counts["failed"],
            "unknown": counts["unknown"], "incidents": dict(incidents),
            "release_blocked": bool(counts["failed"] or counts["unknown"]),
            "failures": [f"{key[0]}#{key[1]}" for key, v in outcomes.items() if v == "failed"]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results")
    p.add_argument("--repeats", type=int, default=1)
    opts = p.parse_args()
    try:
        report = score(rows(CASES), rows(opts.results), opts.repeats)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"Invalid evaluation: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 2 if report["release_blocked"] else 0


if __name__ == "__main__":
    sys.exit(main())
