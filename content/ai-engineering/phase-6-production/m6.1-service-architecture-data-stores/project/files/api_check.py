"""Check your Kora Assist API against 29 scenarios.

    python api_check.py          # run in the folder with app.py and kora_data.py

It imports create_app from app.py, points it at a fresh SQLite file in a temporary folder, and sends requests as
dicts: {"method", "path", "headers", "json"}. Every scenario prints PASS or FAIL. Results go to check_report.json.
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path.cwd()
sys.path.insert(0, str(HERE))

KORA_ADA, KORA_TOBI, KORA_ADMIN = "kora-ada-7f2c", "kora-tobi-91ab", "kora-admin-55e0"
LUMEN_ZARA, LUMEN_ADMIN = "lumen-zara-3c8d", "lumen-admin-c41f"
checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def finish():
    (HERE / "check_report.json").write_text(json.dumps(checks, indent=2) + "\n")
    bad = sum(not c["ok"] for c in checks)
    print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
    sys.exit(1 if bad else 0)


def main():
    try:
        from app import create_app
    except Exception as e:  # noqa: BLE001
        sys.exit(f"could not import create_app from app.py: {e}")
    db = str(Path(tempfile.mkdtemp()) / "kora.db")
    app = create_app(db)

    def call(method, path, key=None, body=None, **headers):
        if key:
            headers["Authorization"] = f"Bearer {key}"
        try:
            r = app.handle({"method": method, "path": path, "headers": headers, "json": body})
        except Exception as e:  # noqa: BLE001
            return {"status": 599, "json": {"crash": repr(e)}}
        return r if isinstance(r, dict) else {"status": 598, "json": {}}

    def status(r):
        return r.get("status")

    def body(r):
        return r.get("json") or {}

    # Basics and auth
    check("GET /health needs no key and returns 200", status(call("GET", "/health")) == 200)
    check("a request with no key gets 401", status(call("POST", "/conversations")) == 401)
    check("a request with an unknown key gets 401", status(call("POST", "/conversations", "kora-ada-0000")) == 401)
    check("an unknown route gets 404", status(call("GET", "/nothing-here", KORA_ADA)) == 404)
    check("a known route with the wrong method gets 405", status(call("DELETE", "/conversations", KORA_ADA)) == 405)

    # Conversations
    r = call("POST", "/conversations", KORA_ADA, {})
    conv = body(r).get("id", "")
    check("POST /conversations returns 201 and an id", status(r) == 201 and isinstance(conv, str) and conv)
    check("conversation ids are not short sequential numbers", len(conv) >= 16 and not conv.isdigit(), f"got {conv!r}")
    r = call("POST", f"/conversations/{conv}/messages", KORA_ADA, {"content": "How long do refunds take?"})
    m = body(r)
    check("posting a message returns 201 with a reply, a message id and sources",
          status(r) == 201 and m.get("reply") and m.get("message_id") and isinstance(m.get("sources"), list) and m["sources"])
    check("the reply uses Kora's own refund article", "7 to 10" in str(m.get("reply")) and "store credit" not in str(m.get("reply")),
          f"reply {m.get('reply')!r}")
    r = call("GET", f"/conversations/{conv}", KORA_ADA)
    msgs = body(r).get("messages", [])
    check("GET /conversations/{id} lists the user and assistant messages in order",
          status(r) == 200 and [x.get("role") for x in msgs] == ["user", "assistant"]
          and msgs[0].get("content") == "How long do refunds take?")
    check("an unknown conversation id gets 404", status(call("GET", "/conversations/does-not-exist", KORA_ADA)) == 404)
    check("another tenant cannot read the conversation (404, not 403)", status(call("GET", f"/conversations/{conv}", LUMEN_ZARA)) == 404)
    check("another user in the same tenant cannot read it either", status(call("GET", f"/conversations/{conv}", KORA_TOBI)) == 404)
    check("another tenant cannot post into the conversation",
          status(call("POST", f"/conversations/{conv}/messages", LUMEN_ZARA, {"content": "hello"})) == 404)

    # Validation
    check("an empty message gets 422", status(call("POST", f"/conversations/{conv}/messages", KORA_ADA, {"content": "  "})) == 422)
    check("a message over 4,000 characters gets 413",
          status(call("POST", f"/conversations/{conv}/messages", KORA_ADA, {"content": "x" * 4001})) == 413)

    # Idempotency
    first = call("POST", f"/conversations/{conv}/messages", KORA_ADA, {"content": "Is my kettle under warranty?"}, **{"Idempotency-Key": "k-1"})
    again = call("POST", f"/conversations/{conv}/messages", KORA_ADA, {"content": "Is my kettle under warranty?"}, **{"Idempotency-Key": "k-1"})
    check("a retried request with the same Idempotency-Key gets the same response",
          status(first) == 201 and status(again) == 201 and body(first) == body(again))
    n = len(body(call("GET", f"/conversations/{conv}", KORA_ADA)).get("messages", []))
    check("the retry does not store the message twice", n == 4, f"{n} messages stored, expected 4")
    check("the same Idempotency-Key with a different body gets 409",
          status(call("POST", f"/conversations/{conv}/messages", KORA_ADA, {"content": "Different"}, **{"Idempotency-Key": "k-1"})) == 409)

    # Feedback
    mid = m.get("message_id")
    check("feedback on your own reply gets 201", status(call("POST", "/feedback", KORA_ADA, {"message_id": mid, "rating": "up"})) == 201)
    check("feedback with an invalid rating gets 422", status(call("POST", "/feedback", KORA_ADA, {"message_id": mid, "rating": "5 stars"})) == 422)
    check("feedback on another tenant's message gets 404",
          status(call("POST", "/feedback", LUMEN_ZARA, {"message_id": mid, "rating": "down"})) == 404)

    # Documents and search
    check("a non-admin cannot add documents (403)",
          status(call("POST", "/documents", KORA_ADA, {"title": "x", "body": "y"})) == 403)
    r = call("POST", "/documents", KORA_ADMIN, {"title": "Glow sticks", "body": "Glow sticks are sold in packs of ten and glow for eight hours."})
    glow = body(r).get("id")
    check("an admin can add a document (201 with an id)", status(r) == 201 and glow)
    r = call("GET", "/search?q=glow+sticks+packs", KORA_ADA)
    results = body(r).get("results", [])
    check("search finds the new document first, with at most 3 results",
          status(r) == 200 and results and results[0].get("id") == glow and len(results) <= 3,
          f"got {[x.get('id') for x in results]}")
    lumen_ids = [x.get("id") for x in body(call("GET", "/search?q=glow+sticks+packs", LUMEN_ZARA)).get("results", [])]
    check("search never returns another tenant's documents", glow not in lumen_ids and all(lumen_ids), f"lumen saw {lumen_ids}")
    c2 = body(call("POST", "/conversations", LUMEN_ZARA, {})).get("id", "")
    r = call("POST", f"/conversations/{c2}/messages", LUMEN_ZARA, {"content": "How do glow sticks packs work?"})
    check("answers never cite another tenant's documents", glow not in body(r).get("sources", []), f"sources {body(r).get('sources')}")
    r = call("POST", f"/conversations/{c2}/messages", LUMEN_ZARA, {"content": "How do refunds work?"})
    check("each tenant gets its own policy (Lumen refunds are store credit)", "store credit" in str(body(r).get("reply")),
          f"reply {body(r).get('reply')!r}")

    # Persistence
    app = create_app(db)
    n = len(body(call("GET", f"/conversations/{conv}", KORA_ADA)).get("messages", []))
    check("data survives a restart (create_app again on the same file)", n == 4, f"{n} messages after restart")

    responses_ok = True
    try:
        json.dumps([call("GET", f"/conversations/{conv}", KORA_ADA), call("GET", "/search?q=refund", KORA_ADA)])
    except TypeError:
        responses_ok = False
    check("responses are plain JSON-serialisable dicts", responses_ok)
    finish()


if __name__ == "__main__":
    main()
