import base64
import hashlib
import hmac
import json


def make_token(user_id, secret, expires_at):
    payload = json.dumps({"sub": user_id, "exp": expires_at}, sort_keys=True)
    return base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=") + ".unsigned"


def read_token(token, secret, now):
    body = token.split(".")[0]
    return json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))["sub"]


def my_results(token, args, db, secret, now):
    user = args.get("user_id") or read_token(token, secret, now)
    rows = [r for r in db if r["user"] == user]
    return {"ok": True, "total": len(rows), "results": rows}
