"""Offline Conflux 2 planning and observation checks. Reads only explicitly supplied inputs."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODES = ("public", "full", "json", "patch", "exact")
STATES = ("passed", "failed", "blocked", "not_run", "not_applicable")
METHODS = ("automated", "browser", "manual", "static", "user")
TIERS = ("none", "script", "tool", "product")


def read_text(path):
    return Path(path).read_text(encoding="utf-8-sig")


def load_plan(window=500000, scenarios=(), active=()):
    """Scenario obligations are independent of which files were preloaded."""
    data = json.loads(read_text(ROOT / "rules.json"))
    if type(window) is not int or window < 1:
        raise ValueError("Window must be a positive integer")
    actions = sorted(set(active) | set(scenarios))
    needed = set(data["base"])
    for action in actions:
        if action not in data["scenarios"]:
            raise ValueError(f"Unknown scenario: {action}")
        needed.update(data["scenarios"][action])
    if window >= 500000:
        profile, preload = "full", set(data["chapters"])
    elif window >= 128000:
        profile, preload = "batch", needed | set(data["batch"])
    else:
        profile, preload = "selective", needed
    return {"profile": profile, "actions": actions, "required": sorted(needed),
            "read": ["SKILL.md"] + [data["chapters"][key] for key in sorted(preload)]}


def selected_numbers(reply: str, offered: list[int], *, current: bool, expects_number: bool) -> list[int]:
    """Resolve a current menu only. Returning indices does not authorize other operations."""
    if not current or expects_number or not re.fullmatch(r"\s*[1-5](?:[\s,，]*[1-5])*\s*", reply):
        return []
    digits = [int(n) for n in re.findall("[1-5]", reply)]
    if len(set(digits)) != len(digits) or not set(digits) <= set(offered):
        return []
    return digits


def require_strings(obj, fields):
    if not isinstance(obj, dict):
        raise ValueError("Expected an object")
    for key in fields:
        if not isinstance(obj.get(key), str) or not obj[key].strip():
            raise ValueError(f"Missing or invalid {key}")


def check_task(task):
    require_strings(task, ("task_id", "revision", "mode", "tier"))
    if task["mode"] not in MODES or task["tier"] not in TIERS:
        raise ValueError("Unknown task mode or tier")
    for key in ("changed", "read_only"):
        if type(task.get(key)) is not bool:
            raise ValueError(f"Expected boolean {key}")
    if task["read_only"] and task["changed"]:
        raise ValueError("Read-only scope cannot include new edits")
    if task["changed"] and task["tier"] == "none":
        raise ValueError("A development change needs a project tier")
    for key in ("constraints", "revoked", "ruled_out"):
        if not isinstance(task.get(key), list) or not all(isinstance(x, str) for x in task[key]):
            raise ValueError(f"Expected list of strings for {key}")
    if not isinstance(task.get("goals"), list) or not task["goals"]:
        raise ValueError("Missing goals")
    seen = set()
    for goal in task["goals"]:
        require_strings(goal, ("id", "expected", "boundary", "status"))
        if goal["id"] in seen or goal["status"] not in STATES:
            raise ValueError("Duplicate goal or invalid status")
        seen.add(goal["id"])
        if goal["status"] in ("passed", "failed"):
            require_strings(goal, ("evidence_ref",))
        else:
            require_strings(goal, ("reason",))
        if goal.get("method") is not None and goal["method"] not in METHODS:
            raise ValueError("Unknown required method")
    return task


def evaluate(task, observations=None):
    """Correlate recorded events. This does not authenticate their source or judge prose."""
    check_task(task)
    if observations is None:
        observations = []
    if not isinstance(observations, list):
        raise ValueError("Observations must be a JSON array")
    events = {}
    for event in observations:
        require_strings(event, ("ref", "task_id", "revision", "goal", "expected", "observed",
                                "boundary", "method", "result"))
        if event["method"] not in METHODS or event["result"] not in ("passed", "failed"):
            raise ValueError("Invalid event method or result")
        if event["ref"] in events:
            raise ValueError("Duplicate event reference")
        events[event["ref"]] = event
    results = {}
    for goal in task["goals"]:
        status = goal["status"]
        if status in ("passed", "failed"):
            event = events.get(goal["evidence_ref"])
            if not event:
                status = "unverified"
            elif event["task_id"] != task["task_id"] or event["revision"] != task["revision"]:
                status = "stale"
            elif (event["goal"] != goal["id"] or event["expected"] != goal["expected"]
                  or event["boundary"] != goal["boundary"] or event["result"] != status
                  or goal.get("method", event["method"]) != event["method"]):
                status = "mismatch"
        results[goal["id"]] = status
    passed = "passed" in results.values() and set(results.values()) <= {"passed", "not_applicable"}
    return {"evidence": "matched" if passed else "incomplete", "results": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--plan", action="store_true")
    group.add_argument("--task")
    parser.add_argument("--window", type=int, default=500000)
    parser.add_argument("--scenario", action="append", default=[])
    parser.add_argument("--active", action="append", default=[])
    parser.add_argument("--observations")
    args = parser.parse_args()
    try:
        if args.plan:
            result = load_plan(args.window, args.scenario, args.active)
        else:
            result = evaluate(json.loads(read_text(args.task)),
                              json.loads(read_text(args.observations)) if args.observations else [])
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if result.get("evidence") == "incomplete" else 0
    except (OSError, ValueError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
