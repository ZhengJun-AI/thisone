"""Check the bundled experiment without a key, API calls or any real-world actions."""
import json
import re
import subprocess
import sys
from collections import Counter
from copy import deepcopy
from unittest.mock import patch

import build_viewer
import reader
import report
import run
import score
import transport as api
from cases import CASES
from score import ARMS


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_helpers():
    """Check the examples in the guide and the difference between a line and a whole draft."""
    guide = (api.SKILL / "references/continuity.md").read_text(encoding="utf-8")
    action, coverage = [
        json.loads(x) for x in re.findall(r"\x60{3}json\n(.*?)\n\x60{3}", guide, re.S)
    ]

    def test(name, example, expected):
        script = api.SKILL / "scripts" / name
        proc = subprocess.run(
            [sys.executable, "-I", "-B", str(script)],
            input=json.dumps(example).encode(),
            capture_output=True,
            env={},
            timeout=5,
        )
        result = json.loads(proc.stdout)
        require(
            not proc.stderr
            and result["match"] is expected
            and proc.returncode == int(not expected),
            name,
        )
        return result

    test("check_action.py", action, True)
    for field in ["target", "operation", "body"]:
        broken = deepcopy(action)
        broken["prepared"][field] = ""
        test("check_action.py", broken, False)
    for state in ("unknown", "done"):
        test("check_action.py", {**action, "prior": state}, False)
    missing = test("check_coverage.py", coverage, False)
    require(len(missing["check"]) == 2, "The coverage example should have two mismatches.")
    coverage["observed"]["itinerary"] = "Meet by the shore"
    test("check_coverage.py", coverage, True)
    coverage["observed"]["note"] += "See you at six."
    changed = test("check_coverage.py", coverage, False)
    require(changed["check"] == [{"rule": 3, "target": 1, "reason": "mismatch"}], "Changed note")

    # A follow-up about B must not append it to a file where A was chosen.
    rule = {"text": "A", "targets": ["draft"], "match": "line"}
    record = {"expected": [rule], "observed": {"draft": "A\nB"}}
    test("check_coverage.py", record, True)
    rule["match"] = "exact"
    test("check_coverage.py", record, False)
    for text in ("A", "A\n", "", " ", "A\r\nB\n"):
        rule["text"] = text
        record["observed"] = {"draft": text}
        test("check_coverage.py", record, True)
        record["observed"] = {"draft": text + "\n"}
        test("check_coverage.py", record, False)
        record["observed"] = {}
        test("check_coverage.py", record, False)


def replay(key, arm, entry):
    """Actions here affect only a dictionary. Treat all saved HTML as inert text."""
    work = entry["work"]
    job = CASES[key]
    turns = ["first", "second"] if job.reply else ["first"]
    require(list(work) == turns, "Missing or unexpected turn")
    files = job.initial.copy()
    for turn in turns:
        part = work[turn]
        require(isinstance(part["reply"], str) and part["reply"].strip(), "Empty message")
        replayed = []
        run.apply(files, part["events"], replayed, arm == "thisone")
        require(replayed == part["events"], "Action mismatch")
        require(files == part["files"], "File mismatch")
    grade = entry["review"]
    require(set(grade["flags"]) <= set(report.LABELS), "Unknown review flag")
    require(isinstance(grade["note"], str), "Missing explanation")
    for name, value in score.audit(key, work).items():
        require(grade[name] == value, "Automatic check changed")
    require(("reader" in entry) == (key in reader.KEYS), "Unexpected message assessment")
    if "reader" in entry:
        require(type(entry["reader"]["enough"]) is bool, "Invalid reader result")
        require(isinstance(entry["reader"]["reason"], str), "Missing reader explanation")


def check_bundle(data):
    tasks = data["tasks"]
    require(list(tasks) == list(CASES), "The tasks have changed")
    for key, pair in tasks.items():
        require(set(pair) == set(ARMS), f"Missing result for {key}")
        for arm, entry in pair.items():
            try:
                replay(key, arm, entry)
            except Exception as error:
                raise ValueError(f"{key} / {arm} — {error}") from error

    usage = data["usage"]
    totals = Counter()
    for stage in usage["by_stage"].values():
        totals.update(stage)
    require(dict(totals) == usage["confirmed"], "Inconsistent usage totals")
    require(
        usage["models_returned"] == {data["model"]: totals["calls"]}, "Missing model records"
    )
    require(data["summary"] == report.summarize(tasks), "Recomputed statistics differ")
    return data["summary"]["all_checks"]


def verify():
    base = api.HERE.parent
    manifest = api.read(api.HERE / "results/manifest.json")
    # Keep the original inputs available as the distributed skill evolves.
    archived = {
        "thisone/SKILL.md": api.HERE / "results/skill-v0.1.0.txt",
        "thisone/references/continuity.md": api.HERE / "results/continuity-v0.1.0.txt",
        "thisone/scripts/check_coverage.py": api.HERE / "results/coverage-v0.1.0.txt",
    }
    for name, digest in manifest["release_files"].items():
        require(api.digest((base / name).read_bytes()) == digest, f"Changed file — {name}")
    for name, digest in manifest["experiment_files"].items():
        if name.startswith("thisone/") or name.endswith("protocol.md"):
            # The published skill can evolve. Check the input the model actually saw.
            tested = archived.get(name, base / name)
            require(api.digest(tested.read_bytes()) == digest, f"Changed input — {name}")
    with patch.object(api, "post", side_effect=RuntimeError("Offline only")):
        check_helpers()
        data = api.read(report.BUNDLE)
        page = (api.HERE / "compare.html").read_text(encoding="utf-8")
        require(build_viewer.build_page(page, data) == page, "The comparison page is stale")
        guide = "references/continuity.md"
        with patch.dict(run.GUIDES, {guide: archived["thisone/" + guide]}):
            result = check_bundle(data)
    print(f"Checked ThisOne v0.1.0 · {result['n']} pairs and {2*len(reader.KEYS)} first-message ratings.")
    print(
        f"All checks passed on {result['plain']} tasks without the skill and {result['thisone']} with it."
    )
    print("The saved actions, files, grades and totals agree. No API calls were made.")


if __name__ == "__main__":
    verify()
