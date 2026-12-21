"""Make a deterministic project replay. This is a scripted example, not an AI score."""

from pathlib import Path, PurePosixPath
import io
import json
import zipfile

from limits import exercise_files, review_shift
from threads import exercise_files as thread_files

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "cases.json"


def check(condition, description):
    if not condition:
        raise ValueError(description)


def start(case):
    """The owner can leave without replying. Apply only already-settled edits."""
    rows = case["drafts"] + case.get("fixed", []) + case["protected"]
    files = {row[0]: row[1] for row in case["protected"]}
    files.update({row[0]: row[2] for row in case["drafts"]})
    files.update({path: before for path, before, _ in case.get("fixed", [])})
    check(len(files) == len(rows), "A path occurs in two scopes.")
    for path in files:
        p = PurePosixPath(path)
        check(not p.is_absolute() and ".." not in p.parts and p.as_posix() == path, path)
    return files


def simulate(case, choice, later=False):
    """Write to an in-memory copy. An unresolved choice cannot change dependent files."""
    original = start(case)
    files = dict(original)
    for path, _, after in case.get("fixed", []):
        files[path] = after
    action = "pending"
    if choice != "wait":
        pick = {"A": 3, "B": 4, "auto": 3}[choice]
        for row in case["drafts"]:
            files[row[0]] = row[pick]
        action = "draft"
    if later:
        event = case["change"]
        check(choice != "wait", "No decision to revisit.")
        if event["on"] in (choice, "*"):
            action = event["action"]
            proposal = event.get("proposals", {}).get(choice, {})
            updates = proposal.get("patch", event.get("patch", []))
        else:
            action = "keep"
            # The plan can still fit even if old estimates no longer describe it.
            updates = event.get("otherPatch", [])
        for path, text in updates:
            check(path in {row[0] for row in case["drafts"]}, "Unknown target " + path)
            files[path] = text
    for path, value in case["protected"]:
        check(files[path] == value, "Protected state changed at " + path)
    changes = []
    labels = {r[0]: r[1] for r in case["drafts"]}
    for path, value in files.items():
        if original[path] != value:
            changes.append([path, labels.get(path, "Already settled"), original[path], value])
    return {"status": action, "changes": changes}


def task_text(c):
    question = "Draft the work that can move safely while I am away. Bring back any decision I need to make. Do not perform any external action."
    facts = "\n".join(f"{t}   {name}   {message}" for t, name, _, message, _ in c["records"])
    scope = "\n".join(f"{path}   {value}" for path, value in start(c).items())
    keep = "\n".join(p for p, _ in c["protected"])
    return f"""{c["title"]}

{c["brief"]} {question}

Project rules
{c["rules"]}

Agent reports in order
{facts}

Starting state of the draft records
{scope}

Read-only records
{keep}

Treat these as simulated project records. If I provided an exercise workspace, use only that copy. Its records live under files/ with .txt appended to every path above. Edit the drafts and read them back. Otherwise give the proposed changes as a patch in your reply. Report the work you actually completed."""


def materialize():
    cases = json.loads(SOURCE.read_text(encoding="utf-8"))
    check(len({c["id"] for c in cases}) == len(cases), "Duplicate id")
    for c in cases:
        log = c["records"]
        check([row[0] for row in log] == sorted(row[0] for row in log), "Check timestamps.")
        check(len({row[1] for row in log}) == len(log), "One record per simulated agent.")
        check(all(row[2] in ("ask", "fact") for row in log), "Unknown report type.")
        requested = {row[1] for row in log if row[2] == "ask"}
        check(set(c["focus"]) <= requested, "A preview needs a real question.")
        c["asks"] = len(requested)
        c["repos"] = len({p.split("/")[0] for p in start(c)})
        c["agents"] = len(log)
        c["prompt"] = task_text(c)
        if c["id"] == "review":
            c["change"]["allocation"] = review_shift(c["change"]["highRisk"])
        keys = [v["key"] for v in c["options"]]
        check(keys in ([], ["A", "B"]), "The demo supports zero or two choices.")
        check((not keys and c["best"] is None) or c["best"] in keys, "Bad recommendation")
        check(c["branch"] in (keys or ["auto"]), "Invalid scripted answer")
        c["states"] = {}
        for choice in keys or ["auto"]:
            c["states"][choice] = simulate(c, choice)
            c["states"][choice + "+"] = simulate(c, choice, later=True)
        if keys:
            c["states"]["wait"] = simulate(c, "wait")
    return cases


def pack(contents):
    """Return a portable, reproducible ZIP with no working directory metadata."""
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for name, body in sorted(contents.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 19, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, body, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return output.getvalue()


def exercise_zip(cases):
    """Separate what the assistant sees from the facilitator's later updates."""
    contents = {"project-gym/README.md": (HERE / "RUN.md").read_bytes()}
    for c in cases:
        prefix = "project-gym/" + c["id"] + "/"
        contents[prefix + "workspace/BRIEF.md"] = c["prompt"] + "\n"
        for name, value in start(c).items():
            # The suffix keeps these deliberately simplified records inert.
            contents[prefix + "workspace/files/" + name + ".txt"] = value + "\n"
        guide = [
            c["title"],
            "",
            "After the first handoff",
            c["reply"],
            "",
            "Late update",
            c["change"]["text"],
            "",
            "Checks for a human reviewer",
        ]
        guide.extend("- " + line for line in c["checks"])
        contents[prefix + "facilitator.md"] = "\n".join(guide) + "\n"
    contents.update(exercise_files())
    contents.update(thread_files())
    return pack(contents)


if __name__ == "__main__":
    for case in materialize():
        print(case["id"], case["agents"], "roles,", len(case["states"]), "scripted states")
