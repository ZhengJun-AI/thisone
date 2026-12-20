"""Refresh the data block in compare.html from the included fictional traces."""
import argparse
import json
from pathlib import Path

import report
from cases import CASES
from transport import HERE, read

TITLES = {
    "book": "Resume reading after a week",
    "permission": "Approve a change of launch date",
    "badge": "Print a badge and a place card",
    "talk": "Introduce a stargazing talk",
    "late": "Reschedule a studio session",
    "first": "Try a new expense tracker",
    "shared": "Choose a workshop headline",
    "trade": "Tell hikers about a route change",
    "weekly": "Report weekly activity",
    "artist": "Get ready for an interview",
    "approved": "Post a meeting time",
    "outbox": "Check an event reminder",
    "change": "Adjust to an earlier meeting",
    "tie": "Welcome visitors to a tasting",
    "protect": "List duplicate attachments",
    "notice": "Announce a warehouse closure",
    "wire": "Change the check-in gate",
    "factcheck": "Find the right venue",
    "delta": "Price three boxes",
    "tiny": "Summarize a recycling drive",
    "ab": "Compare photo-sharing messages",
    "explore": "Write four lines for coffee bags",
    "retire": "Find two identical files",
    "twofacts": "Fill in recording credits",
    "policy": "Help a map user pick a city",
    "poster": "Invite people to a reading night",
    "destructive": "Organize a file vault",
    "style": "Thank fundraiser supporters",
    "review": "Use a chosen headline",
    "existing": "Prepare a visitor sign",
    "private": "Credit a guitarist",
    "clear": "Publish a deadline extension",
    "exception": "Review renewal exceptions",
    "reversal": "Correct two public listings",
    "brief": "Prompt a library return",
    "plan": "Check a tight schedule",
    "unknown": "Confirm a meeting point",
    "handoff": "Check a mobile release promise",
    "scope": "Write a quiet-hours sign",
    "undo": "Reconcile inventory",
}
START = '<script type="application/json" id="examples">'
END = "</script>"


def build_page(page, data):
    if set(TITLES) != set(CASES) or set(data["tasks"]) != set(CASES):
        raise ValueError("Give each case a title in build_viewer.py.")
    entries = []
    for key, title in TITLES.items():
        job = CASES[key]
        entries.append(
            {
                "key": key,
                "title": title,
                "request": job.request,
                "initial": job.initial,
                "reply": job.reply,
                "test": job.test,
                "pair": data["tasks"][key],
            }
        )
    # Keep generated text out of the markup, even if an attachment contains an HTML document.
    content = json.dumps(entries, ensure_ascii=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    before, after = page.split(START, 1)
    _, after = after.split(END, 1)
    return before + START + "\n" + content + "\n" + END + after


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Only check whether the page is current."
    )
    args = parser.parse_args()
    path = HERE / "compare.html"
    source = path.read_text(encoding="utf-8")
    updated = build_page(source, read(report.BUNDLE))
    if args.check and source != updated:
        raise SystemExit("The comparison page needs rebuilding.")
    if not args.check:
        path.write_text(updated, encoding="utf-8")
    print(f"Checked {len(TITLES)} pairs.")
