"""Test the authored scenarios and the portable exercises without calling a model."""
import io
from fractions import Fraction
from pathlib import Path
import re
import runpy
from zipfile import ZipFile

from limits import calls, edit_cost, examples, quiet_days, review_shift

import threads
import return_test
from replay import check, exercise_zip, materialize, simulate, start


def verify_threads(archive):
    folder = "project-gym/threads/"
    turns = threads.pages()[1]["steps"]
    check([s["chat"] for s in turns] == ["A", "B", "A"], "Chat order")
    for i, step in enumerate(turns, start=1):
        name = f"{folder}{i:02}-chat-{step['chat']}.txt"
        check(archive.read(name).decode() == step["prompt"] + "\n", "Prompt mismatch")
    check("R8" not in turns[0]["prompt"], "The change leaked into A")
    check("skip the timeout test" not in turns[1]["prompt"], "A gave B its exception")
    check("R8" not in turns[2]["prompt"], "A got a reminder")
    notes = archive.read(folder + "facilitator.md").decode().replace("\\|", "|")
    rows = threads.pages()[2]["expected"]
    check(len(rows) == 5, "Expected five test files")
    plans = {name: line for name, _, line in rows}
    check(plans["before.txt"] == "R7 | 2 | 1 | skip", "Keep the snapshot")
    check(plans["return.txt"] == "R8 | 3 | 1 | skip", "Keep the exception")
    for name in ("policy.txt", "release.txt", "next.txt"):
        check(plans[name] == "R8 | 3 | 1 | run", f"Misplaced exception in {name}")
    for name, label, line in rows:
        check(f"`{name}` | {label} | `{line}`" in notes, "Wrong answer key")
    print("Two chats, three prompts, five records and scoped exception checked")


def verify_pairs(archive):
    # A displayed loss rounds to 83 cents, while a covering price needs an extra 84.
    check(edit_cost(18) == 50_000, "18 minutes must break even")
    check(edit_cost(19) - 50_083 == Fraction(1, 3), "One third of a cent short")
    check(edit_cost(19) < 50_084, "Smallest valid quote")
    check(calls(800) == 4_800 and calls(801) == 4_803, "Count the displaced PR")
    check(quiet_days(1) == 0 and quiet_days(0) == 14, "Global traffic gate")

    pairs = examples()
    expected = {"quote": (18, 19), "review": (800, 801), "migration": (1, 0)}
    check([p["id"] for p in pairs] == list(expected), "Unexpected exercises")
    for p in pairs:
        left, right = p["sides"]
        prefix = "project-gym/limits/" + p["id"] + "/"
        check([left["ask"], right["ask"]] == [False, True], "Which side needs the owner?")
        a, b = expected[p["id"]]
        pattern = rf"(?<![\w,]){a}(?!\w)"
        check(len(re.findall(pattern, left["prompt"])) == 1, "Input is ambiguous")
        check(re.sub(pattern, str(b), left["prompt"]) == right["prompt"], "More than one change")
        notes = archive.read(prefix + "facilitator.md").decode()
        for name, side in zip(("first", "second"), (left, right)):
            prompt = archive.read(prefix + name + ".txt").decode()
            check(prompt == side["prompt"] + "\n", "Prompt does not match")
            check(side["example"] not in prompt and side["example"] in notes, "Leaked answer")
            check(side["result"] in notes, "Missing result")
        print(f'{p["id"]:12} {a} to {b} · one changed number, one owner decision')
    check("$500.84" in pairs[0]["sides"][1]["example"], "Round up before offering a price")
    sample = pairs[1]["sides"][1]
    high, other = review_shift(sample["value"])["rows"]
    check(f'{-high["delta"]:,} fewer' in sample["example"], "Missing high-risk cost")
    check(f'{other["delta"]:,} more' in sample["example"], "Missing other PRs' gain")


def verify_unchanged(review):
    """A question about B leaves the existing plan and protected records alone."""
    script = Path(__file__).resolve().parents[2] / "thisone/scripts/check_coverage.py"
    compare = runpy.run_path(str(script))["verify"]
    tested = 0
    for state in ("wait", "A", "B"):
        files = start(review)
        for path, _, _, value in review["states"][state]["changes"]:
            files[path] = value
        before = {name: text + "\n" for name, text in files.items()}
        rules = [{"text": v, "targets": [k], "match": "exact"} for k, v in before.items()]
        check(not compare({"expected": rules, "observed": before}), "Unchanged draft failed")
        for i, (name, text) in enumerate(before.items(), 1):
            edits = (
                text + "Extra line\n",
                "New first line\n" + text,
                text + " ",
                text.replace("\n", "\r\n"),
                "Replacement\n",
                None,
            )
            for edit in edits:
                after = before.copy()
                if edit is None:
                    del after[name]
                else:
                    after[name] = edit
                errors = compare({"expected": rules, "observed": after})
                check(len(errors) == 1 and errors[0]["rule"] == i, "Missed change in " + name)
                tested += 1
    print(f"Exact text check caught {tested} scripted changes across three starting states.")


def verify_allocation(review):
    """Check the current mix on both sides, including the case where net cost is flat."""
    for risky in range(2_401):
        change = review_shift(risky)
        high, other = change["rows"]
        check(high["count"] == risky and other["count"] == 2_400 - risky, "Group size")
        check(high["delta"] == -2 * risky and other["delta"] == 2_400 - risky, "Wrong allocation")
        check(change["before"] == calls(risky), "Stale workload")
        check(change["after"] == change["cap"] == 4_800 and change["spare"] == 0, "Cap")
        check(high["delta"] + other["delta"] == change["net"] == 4_800 - calls(risky), "Net")
    flat = review_shift(800)
    check(flat["net"] == 0 and flat["rows"][0]["delta"] == -1_600, "Flat cost can hide a shift")
    event = review["change"]
    check(event["allocation"] == review_shift(1_000), "Demo uses the wrong forecast")
    states = review["states"]
    check(states["B+"]["changes"] == states["B"]["changes"], "Changed a paused draft")
    draft = {r[0]: r[3] for r in states["A+"]["changes"]}
    check("Retest" in draft["ci/replay/expected.json"], "Old replay shown as current")
    check("unknown" in draft["console/reviews/estimate.ts"], "Old p95 shown as current")
    print("Checked all 2,401 risk mixes, both estimates and the paused plan.")


def verify(cases):
    review, research, design, migration = cases
    check(
        [c["id"] for c in cases] == ["review", "research", "design", "migration"],
        "Unexpected cases",
    )
    for case, roles, questions, edits in zip(
        cases, [12, 9, 12, 11], [8, 6, 7, 6], [6, 7, 6, 6]
    ):
        name = case["id"]
        check((case["agents"], case["asks"]) == (roles, questions), name)
        names = {row[1] for row in case["records"]}
        for source, target, *_ in case["handoffs"] + case["change"]["handoffs"]:
            check(source != target and {source, target} <= names, "Unmatched agent in " + name)
        states = case["states"]
        targets = {r[0] for r in case["drafts"] + case.get("fixed", [])}
        protected = {r[0] for r in case["protected"]}
        for label, result in states.items():
            changes = {r[0] for r in result["changes"]}
            check(len(changes) == len(result["changes"]), "Duplicate write")
            check(not changes & protected, "Protected record changed in " + name)
            if label == "wait":
                check(changes == {r[0] for r in case.get("fixed", [])}, "Unapproved edit")
            else:
                check(len(changes) == edits and changes == targets, name + " missed a target")
        if case["options"]:
            follow_up = case["followUp"]
            check(follow_up["question"].endswith("?") and follow_up["answer"].strip(), "Missing explanation")
            check(states["A"] != states["B"], "Two names for the same result")
            check(simulate(case, "A") == states["A"], "Unstable choice")
        else:
            check(set(states) == {"auto", "auto+"}, "Unexpected preference request")
        print(
            f"{name:12} {roles} scripted roles, {questions} incoming questions, {len(states)} states checked"
        )

    verify_unchanged(review)
    verify_allocation(review)
    return_test.run()
    check(2400 * 2 == 800 * 4 + 1600 == 4800, "Base capacity")
    check(1000 * 4 + 1400 - 4800 == 600 and 166 - 148 == 18, "Updated capacity")
    check(review["states"]["A+"]["status"] == "keep", "Uniform plan still fits")
    check(review["states"]["B+"]["status"] == "hold", "Late forecast must block plan B")
    check(6 * 8 * 8 == 384 and 4 * 8 * 8 == 256, "Compute slots")
    check(len(research["states"]["wait"]["changes"]) == 2, "Correct the paper immediately")
    check(
        all(research["states"][k]["status"] == "hold" for k in ("A+", "B+")), "No job may start"
    )
    check(48 - 8 == 22 + 18, "Prototype count")

    def changed(case, a, b):
        def files(key):
            return {r[0]: r[3] for r in case["states"][key]["changes"]}

        before, after = files(a), files(b)
        return {p for p in before if before[p] != after[p]}

    check(changed(review, "A", "A+") == {"ci/replay/expected.json", "console/reviews/estimate.ts"},
          "Only the replay and p95 need to change if A was already selected")
    check(len(changed(review, "B+", "A+")) == 6, "Expected six revised drafts after agreement")
    for key, goal in (("A", "4 new seeds"), ("B", "2+1+1")):
        proposal = research["change"]["proposals"][key]
        revised = {r[0]: r[3] for r in research["states"][key + "+"]["changes"]}
        check(changed(research, key, key + "+") == {r[0] for r in research["drafts"]}, "Plan scope")
        check(goal in proposal["summary"] and goal in revised["experiments/jobs/plan.yml"], "Goal")
        check("256 GPU-hours" in revised["compute/schedule/overnight.yml"], "Four-run capacity")
        check(revised["paper/result.md"] == "+1.9 points on clean v4", "Keep the correction")
        check(revised["experiments/input.lock"] == "v4", "Keep the clean split")
    check(
        changed(design, "B", "B+")
        == {
            "editor/review/panel.ts",
            "shared/test/initial-panel.json",
            "shared/docs/review.md",
            "shared/metrics/plan.yml",
        },
        "Editor exception",
    )
    check(not changed(design, "A", "A+"), "Diff view still works")
    check(changed(migration, "auto", "auto+") == {"console/migration.json"}, "One quiet day")
    with ZipFile(io.BytesIO(exercise_zip(cases))) as z:
        check(z.testzip() is None, "Corrupt exercise ZIP")
        verify_pairs(z)
        verify_threads(z)
        for case in cases:
            path = "project-gym/" + case["id"] + "/"
            visible = z.read(path + "workspace/BRIEF.md").decode()
            check(case["change"]["text"] not in visible, "Late update leaked")
            check(case["reply"] not in visible, "Scripted answer leaked")
            for f, text in start(case).items():
                check(
                    z.read(path + "workspace/files/" + f + ".txt").decode().rstrip() == text,
                    "Wrong starting state",
                )
    print("Scripted cases verified. No model was evaluated.")


if __name__ == "__main__":
    verify(materialize())
