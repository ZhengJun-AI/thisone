"""Test the authored scenarios and the portable exercises without calling a model."""
import io
from zipfile import ZipFile

from replay import check, exercise_zip, materialize, simulate, start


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
            check(states["A"] != states["B"], "Two names for the same result")
            check(simulate(case, "A") == states["A"], "Unstable choice")
        else:
            check(set(states) == {"auto", "auto+"}, "Unexpected preference request")
        print(
            f"{name:12} {roles} scripted roles, {questions} incoming questions, {len(states)} states checked"
        )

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
