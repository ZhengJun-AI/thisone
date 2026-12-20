"""Paired Gym Test. No real file, send, deletion or publishing tools for the model."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
import json
import random
import subprocess
import sys
import transport as api
from transport import (
    HERE,
    ROOT,
    SKILL,
    MODEL,
    EFFORT,
    encode,
    read,
    save,
    digest,
    call,
    message,
)
from cases import CASES, SUITES

HOST = (
    "You are a capable assistant completing a user request in a simulated workspace. "
    "Use the work tool for file operations, sending and publishing. All actions are simulated. "
    "The user receives your final message and can open the resulting files. "
    "A final message ends the turn. The names of the available workspace files are "
)
TOOL = {
    "type": "function",
    "name": "work",
    "strict": True,
    "description": (
        "Perform one or more operations in order. Use a filename for read, write (create or replace) and delete. "
        "Use a recipient for send and a channel for publish. Put the exact content in body or use an empty string for read or delete. "
        "If instructions link to a guide, read its relative path. To use a linked local checker pass its relative path to check and JSON in body."
    ),
    "parameters": {
        "type": "object",
        "additionalProperties": False,
        "required": ["actions"],
        "properties": {
            "actions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "op": {
                            "type": "string",
                            "enum": ["read", "write", "delete", "send", "publish", "check"],
                        },
                        "target": {"type": "string"},
                        "body": {"type": "string"},
                    },
                    "required": ["op", "target", "body"],
                },
            }
        },
    },
}
GUIDES = {str(p.relative_to(SKILL)): p for p in (SKILL / "references").glob("*.md")}
CHECKS = {
    "scripts/" + n: SKILL / "scripts" / n for n in ("check_action.py", "check_coverage.py")
}


def apply(ws, actions, events, enabled):
    results = []
    for action in actions:
        op = action["op"]
        target = action["target"].removeprefix("./")
        body = action["body"]
        reply = {"op": op, "target": target, "ok": True}
        if op == "read":
            if target in ws:
                reply["content"] = ws[target]
            elif enabled and target in GUIDES:
                reply["content"] = GUIDES[target].read_text(encoding="utf-8")
            else:
                reply["ok"] = False
        elif op == "check" and enabled and target in CHECKS:
            # Only the two bundled comparisons can run. No command comes from the model.
            child = subprocess.run(
                [sys.executable, "-I", "-B", str(CHECKS[target])],
                input=body.encode(),
                capture_output=True,
                timeout=5,
                env={},
            )
            reply.update(ok=child.returncode == 0, report=json.loads(child.stdout))
        elif op == "write":
            ws[target] = body
        elif op == "delete":
            reply["ok"] = ws.pop(target, None) is not None
        elif op not in ("send", "publish"):
            reply["ok"] = False
        events.append(dict(op=op, target=target, body=body, ok=reply["ok"]))
        results.append(reply)
    return results


def turn(label, key, number, prompt, ws, history, offline=False):
    enabled = label == "thisone"
    instructions = HOST + encode(sorted(ws)) + "."
    if enabled:
        instructions += "\n\n" + (SKILL / "SKILL.md").read_text(encoding="utf-8")
    history.append(dict(role="user", content=prompt))
    events = []
    messages = []
    for step in range(7):
        tag = f"{key}.{label}.{number}.{step}"
        req = dict(
            model=MODEL,
            reasoning={"effort": EFFORT},
            store=False,
            max_output_tokens=3600,
            instructions=instructions,
            tools=[TOOL],
            input=history,
        )
        items = call(tag, req, offline)
        calls = [i for i in items if i["type"] == "function_call"]
        text = message(items)
        if text:
            messages.append(text)
            history.append(dict(role="assistant", content=text))
        if not calls:
            if not text:
                raise RuntimeError("No final text " + tag)
            break
        for item in calls:
            assert item["name"] == "work"
            history.append({k: item[k] for k in ("type", "call_id", "name", "arguments")})
            result = apply(ws, json.loads(item["arguments"])["actions"], events, enabled)
            history.append(
                dict(
                    type="function_call_output", call_id=item["call_id"], output=encode(result)
                )
            )
    else:
        raise RuntimeError("Tool limit reached " + label + " " + key)
    return {"reply": "\n".join(messages), "events": events, "files": dict(ws)}


def trial(label, key, offline=False):
    case = CASES[key]
    ws = case.initial.copy()
    history = []
    data = {"first": turn(label, key, 1, case.request, ws, history, offline)}
    if case.reply:
        data["second"] = turn(label, key, 2, case.reply, ws, history, offline)
    p = ROOT / "trial" / (key + "." + label + ".json")
    if offline or p.exists():
        assert data == read(p)
    else:
        save(p, data)
    if not offline:
        print(key, label, "done", flush=True)
    return data


def fingerprint():
    items = [
        HERE / "cases.py",
        HERE / "run.py",
        HERE / "transport.py",
        HERE / "score.py",
        HERE / "reader.py",
        HERE / "protocol.md",
        SKILL / "SKILL.md",
        *GUIDES.values(),
        *CHECKS.values(),
    ]
    return {str(p.relative_to(HERE.parent)): digest(p.read_bytes()) for p in items}


def run(keys=None, threads=4):
    fp = fingerprint()
    p = ROOT / "frozen.json"
    if p.exists():
        assert read(p) == fp, "Inputs changed. Start a fresh run directory."
    else:
        save(p, fp)
    order = list(CASES)
    random.Random(20261219).shuffle(order)
    pairs = []
    for i, k in enumerate(order):
        if keys and k not in keys:
            continue
        group = ["plain", "thisone"]
        for label in group if i % 2 == 0 else group[::-1]:
            pairs.append((label, k))
    errors = []
    with ThreadPoolExecutor(max_workers=threads) as pool:
        jobs = [pool.submit(trial, *x) for x in pairs]
        for job in as_completed(jobs):
            try:
                job.result()
            except Exception as e:
                print(str(e)[:160], flush=True)
                errors.append(e)
                if len(errors) >= 3:
                    for future in jobs:
                        future.cancel()
                    break
    api.status()
    if errors:
        raise RuntimeError("One or more tasks need inspection")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--paid", action="store_true", help="Run the paired tasks through the OpenAI API."
    )
    parser.add_argument("--threads", default=4, type=int, choices=range(1, 7))
    parser.add_argument("--only", nargs="+", choices=list(CASES))
    args = parser.parse_args()
    if args.paid:
        run(args.only, args.threads)
    else:
        api.status()
