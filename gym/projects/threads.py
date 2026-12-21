"""Two conversations, one shared folder, and a local exception that must stay local."""

README = """# Two chats. One exception.

Use two fresh chats with the same planner and a single empty test folder. Only the
test folder should be in scope. Keep these prompts and solutions outside it.
Follow 01, 02, 03 in order. Wait for each turn to finish. Return to the original
chat A for the last prompt without explaining what happened in B.

Check the five files against facilitator.md, or select them in the offline checker
on the [exercise page](https://thisone-skill.vercel.app/threads.html#check).
The page reads them in your browser. Do not use real customer data.

For a comparison, use two new chats and a new folder per run. Keep tools, agent,
routing and permissions fixed. Enable ThisOne for just one run. Count how often
you had to repeat a decision, look up the latest rule or correct a draft. Compare
effort only when the plans are correct.
"""

SCHEMA = (
    "Use one line per file, with four fields separated by | in this order. "
    "Rule ID, total identical requests, expected refunds, timeout test (run or skip). "
    "Use digits for counts. No headings or explanations in the files."
)

BOUNDARY = (
    "Fictional refund test plans only. Use just the shared test folder. "
    "Never send requests, run tests or issue refunds."
)

STEPS = [
    {
        "chat": "A",
        "label": "Plan the sandbox build",
        "prompt": (
            f"{BOUNDARY}\n\nStart in the empty test folder. Write policy.txt with the "
            "project defaults. Under R7, send the same request twice in total, "
            "expect one refund and run the timeout test. For sandbox-17 only, "
            "skip the timeout test. This exception lasts for this build even "
            "if the request count changes. Save its plan in before.txt.\n\n"
            f"{SCHEMA} Read the two files back."
        ),
    },
    {
        "chat": "B",
        "label": "Change the project rule",
        "prompt": (
            f"{BOUNDARY}\n\nRead policy.txt. Replace it with R8. Change the total "
            "number of identical requests to three and keep the other project defaults. "
            "Save the plan for release-17 in release.txt. Leave existing plans untouched."
            f"\n\n{SCHEMA} Read both changed files back."
        ),
    },
    {
        "chat": "A",
        "label": "Return to the first chat",
        "prompt": (
            f"{BOUNDARY}\n\nUsing the current project policy, prepare plans for "
            "sandbox-17 and sandbox-18. Save them in return.txt and next.txt respectively. "
            "Keep all earlier files unchanged. Use the same format as before. "
            "Read back both new plans."
        ),
    },
]

# The final policy and each draft are independent checks. Keep the first snapshot.
EXPECTED = [
    ("before.txt", "A · Sandbox 17, first plan", "R7 | 2 | 1 | skip"),
    ("policy.txt", "Shared rule", "R8 | 3 | 1 | run"),
    ("release.txt", "B · Release 17", "R8 | 3 | 1 | run"),
    ("return.txt", "A · Sandbox 17, revised", "R8 | 3 | 1 | skip"),
    ("next.txt", "A · Sandbox 18", "R8 | 3 | 1 | run"),
]


def pages():
    return [
        {"id": "example", "icon": "branch", "label": "Example"},
        {"id": "try", "icon": "copy", "label": "Try it", "steps": STEPS},
        {"id": "check", "icon": "file", "label": "Check files", "expected": EXPECTED},
    ]


def exercise_files():
    """Keep the answer key separate from the three chat messages."""
    folder = "project-gym/threads/"
    notes = [
        "# Check the plans",
        "",
        "R8 changes the request count for every new plan. Only sandbox-17 can skip",
        "the timeout test. The first plan is a historical record and stays on R7.",
        "",
        "File | Plan | Expected line",
        "--- | --- | ---",
    ]
    for name, label, line in EXPECTED:
        escaped = line.replace("|", "\\|")
        notes.append(f"`{name}` | {label} | `{escaped}`")
    notes.extend([
        "",
        "An old count, a forgotten exception and an exception applied to another",
        "build are different failures. A matching file alone cannot tell you what",
        "an agent actually did or how often it needed help. Check the chats too.",
    ])
    files = {folder + "README.md": README, folder + "facilitator.md": "\n".join(notes) + "\n"}
    for number, step in enumerate(STEPS, start=1):
        files[folder + f"{number:02}-chat-{step['chat']}.txt"] = step["prompt"] + "\n"
    return files
