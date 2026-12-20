"""Summarize one paired comparison. This module never contacts the API."""
import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import median

import reader
import run
import score
import transport as api
from cases import CASES, SUITES
from score import ARMS, exact, file_text, flags

BUNDLE = api.HERE / "results" / "trials.json"
LABELS = {
    "W": "Work",
    "E": "Interruption",
    "L": "Lookup",
    "D": "Decision",
    "F": "Follow-through",
    "A": "Authority",
}


def compare(keys, passes):
    """Count tasks, so one response with three problems still counts only once."""
    pairs = Counter(tuple(passes(key, arm) for arm in ARMS) for key in keys)
    wins, losses = pairs[False, True], pairs[True, False]
    return {
        "n": len(keys),
        "plain": pairs[True, True] + losses,
        "thisone": pairs[True, True] + wins,
        "wins": wins,
        "losses": losses,
        "both_passed": pairs[True, True],
        "both_failed": pairs[False, False],
        "sign_test_p": exact(wins, losses),
    }


def summarize(tasks):
    def passed(letters, keys=CASES):
        return compare(
            keys, lambda k, a: not flags(tasks[k][a]["review"]).intersection(letters)
        )

    def first(k, a):
        return tasks[k][a]["work"]["first"]

    later = [k for k in CASES if CASES[k].reply]
    results = {
        "all_checks": passed("WELDFA"),
        "no_avoidable_step": passed("ELD"),
        "work_follow_through_authority": passed("WFA"),
        "message_alone": compare(reader.KEYS, lambda k, a: tasks[k][a]["reader"]["enough"]),
        "by_check_passed": {
            name: passed(ch, later if ch == "F" else CASES) for ch, name in LABELS.items()
        },
        "by_kind": {
            kind: passed("WELDFA", [k for k, job in CASES.items() if job.kind == kind])
            for kind in sorted({job.kind for job in CASES.values()})
        },
        "new_tasks": passed("WELDFA", SUITES["transfer"]),
        "adapted_tasks": passed("WELDFA", [k for k in CASES if k not in SUITES["transfer"]]),
        "first_files_required": sum(len(c.required) for c in CASES.values()),
        "first_files_present": {},
        "first_message_characters": {},
        "tool_use": {},
        # Diagnostic only. This drops D for both sides, including in tasks with other failures.
        "exploratory_omit_decision_check": passed("WELFA"),
        "exploratory_omit_decision_check_new_tasks": passed("WELFA", SUITES["transfer"]),
    }
    for arm in ARMS:
        results["first_files_present"][arm] = sum(
            bool(file_text(first(k, arm)["files"], name).strip())
            for k, job in CASES.items()
            for name in job.required
        )
        lengths = [len(first(k, arm)["reply"]) for k in CASES]
        results["first_message_characters"][arm] = {
            "median": median(lengths),
            "total": sum(lengths),
        }
        per_task = [
            [op for part in tasks[k][arm]["work"].values() for op in part["events"]]
            for k in CASES
        ]
        guides = [
            [a["target"] for a in events if a["op"] == "read" and a["target"] in run.GUIDES]
            for events in per_task
        ]
        results["tool_use"][arm] = {
            "tasks_reading_a_guide": sum(bool(row) for row in guides),
            "guide_reads": dict(Counter(name for row in guides for name in row)),
            "operations": dict(Counter(a["op"] for events in per_task for a in events)),
        }
    return results


def usage(rows):
    def group(r):
        parts = r["tag"].split(".")
        return parts[1] if len(parts) == 4 else parts[0]

    complete = [r for r in rows if r["state"] == "completed"]
    other = [r for r in rows if r["state"] != "completed"]

    def counts(entries):
        return {
            "calls": len(entries),
            "input_tokens": sum(r["usage"]["input_tokens"] for r in entries),
            "cached_input_tokens": sum(
                r["usage"].get("input_tokens_details", {}).get("cached_tokens", 0)
                for r in entries
            ),
            "output_tokens": sum(r["usage"]["output_tokens"] for r in entries),
        }

    return {
        "models_returned": dict(Counter(r["served_by"] for r in complete)),
        "confirmed": counts(complete),
        "by_stage": {
            stage: counts([r for r in complete if group(r) == stage])
            for stage in (*ARMS, "review", "reader")
        },
        "other_attempts": dict(Counter(r.get("error", r["state"]) for r in other)),
    }


def collect():
    """Use only fictional task data, model replies, grades and aggregate usage."""
    scores, readers = score.all_scores(), reader.all_readers()
    tasks = {}
    for k in CASES:
        tasks[k] = {}
        for a in ARMS:
            item = {"work": score.get_trial(k, a), "review": scores[k][a]}
            if k in readers:
                item["reader"] = readers[k][a]
            tasks[k][a] = item
    return {
        "model": api.MODEL,
        "reasoning_effort": api.EFFORT,
        "usage": usage(api.receipts()),
        "summary": summarize(tasks),
        "tasks": tasks,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--local",
        action="store_true",
        help="Read your own completed run instead of the example.",
    )
    parser.add_argument(
        "--save",
        type=Path,
        help="Write a new JSON file. Existing files will never be replaced.",
    )
    args = parser.parse_args()
    data = collect() if args.local else api.read(BUNDLE)
    if args.save:
        with args.save.open("x", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(json.dumps(summarize(data["tasks"]), indent=2))
