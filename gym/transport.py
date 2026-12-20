"""OpenAI Responses with a local usage ledger and resumable read-only simulations."""
from pathlib import Path
import hashlib
import json
import os
import re
import threading
import time
import uuid
from urllib.request import HTTPRedirectHandler, Request, build_opener

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "thisone"
ROOT = Path(os.environ.get("THISONE_RUN_DIR", HERE.parent.parent / ".thisone-gym")).resolve()
MODEL = "gpt-6.3-astra"
EFFORT = "medium"
LOCK = threading.Lock()
CLIENT = None
MAX_REQUESTS = 360
MAX_TOKENS = 1300000


def encode(item):
    return json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(content):
    return hashlib.sha256(
        content if isinstance(content, bytes) else content.encode()
    ).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, item):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp-" + uuid.uuid4().hex)
    with tmp.open("x", encoding="utf-8") as f:
        os.chmod(tmp, 0o600)
        f.write(encode(item))
    tmp.replace(path)


def receipts():
    return [read(p) for p in (ROOT / "ledger").glob("*.json")]


def status():
    from collections import Counter

    rows = receipts()
    print(
        "Requests",
        dict(Counter(r["state"] for r in rows)),
        "input",
        sum(r.get("usage", {}).get("input_tokens", 0) for r in rows),
        "output",
        sum(r.get("usage", {}).get("output_tokens", 0) for r in rows),
        "trials",
        len(list((ROOT / "trial").glob("*.json"))),
    )


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def post(req, ident):
    payload = encode(req).encode()
    if CLIENT is not None:
        return CLIENT.request(
            "/responses", data=payload, content_type="application/json", client_id=ident
        )
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Set OPENAI_API_KEY to run a paid comparison.")
    request = Request(
        "https://api.openai.com/v1/responses",
        data=payload,
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "X-Client-Request-Id": ident,
        },
    )
    with build_opener(NoRedirect()).open(request, timeout=300) as resp:
        return json.load(resp), resp.headers.get("x-request-id")


def call(tag, req, offline=False):
    if not re.fullmatch("[a-z0-9.-]+", tag):
        raise ValueError("Invalid request name")
    serialized = encode(req)
    sha = digest(serialized)
    p = ROOT / "ledger" / (tag + ".json")
    if offline:
        old = read(p)
        assert old["sha"] == sha and old["state"] == "completed"
        return old["output"]
    for attempt in range(3):
        with LOCK:
            if p.exists():
                old = read(p)
                if old["sha"] == sha and old["state"] == "completed":
                    return old["output"]
                raise RuntimeError("Inspect saved request " + tag)
            rows = receipts()
            reserve = len(serialized.encode()) + req["max_output_tokens"]
            used = sum(
                r["usage"]["total_tokens"] if "usage" in r else r["reserve"] for r in rows
            )
            if len(rows) >= MAX_REQUESTS or used + reserve > MAX_TOKENS:
                raise RuntimeError("Run limit reached")
            r = dict(
                tag=tag,
                start=time.time(),
                client_id=str(uuid.uuid4()),
                sha=sha,
                model=req["model"],
                state="pending",
                reserve=reserve,
            )
            save(p, r)
        try:
            response, rid = post(req, r["client_id"])
        except Exception as err:
            reason = type(getattr(err, "reason", err)).__name__
            status_code = getattr(err, "status", getattr(err, "code", None))
            r.update(state="unconfirmed", error=reason, end=time.time(), status=status_code)
            save(p, r)
            if attempt < 2 and (
                reason
                in (
                    "SSLEOFError",
                    "gaierror",
                    "ConnectionRefusedError",
                    "ConnectionResetError",
                    "RemoteDisconnected",
                )
                or status_code == 429
            ):
                # No external tool effects. Keep the failed attempt separately.
                with LOCK:
                    p.rename(p.with_name(tag + ".failed-" + r["client_id"] + ".json"))
                time.sleep(2**attempt)
                continue
            raise RuntimeError(f"{tag} {reason} {status_code}") from None
        out = [o for o in response["output"] if o["type"] in ("message", "function_call")]
        r.update(
            end=time.time(),
            state=response["status"],
            request_id=rid,
            response_id=response["id"],
            served_by=response["model"],
            usage=response["usage"],
            output=out,
        )
        save(p, r)
        if r["state"] != "completed":
            raise RuntimeError("Incomplete response " + tag)
        return out
    raise RuntimeError(tag)


def message(items):
    return "\n".join(
        p["text"]
        for item in items
        if item["type"] == "message"
        for p in item["content"]
        if p["type"] == "output_text"
    ).strip()
