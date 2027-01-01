import base64
import hashlib
import hmac
import json


def _b64(data):
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _unb64(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _sign(part, secret):
    return _b64(hmac.new(secret, part.encode("ascii"), hashlib.sha256).digest())


def make_token(user_id, secret, expires_at):
    part = _b64(json.dumps({"sub": user_id, "exp": expires_at}, sort_keys=True).encode("utf-8"))
    return part + "." + _sign(part, secret)


def read_token(token, secret, now):
    pieces = token.split(".") if isinstance(token, str) else []
    if len(pieces) != 2:
        raise PermissionError("bad token")
    part, sig = pieces
    if not hmac.compare_digest(sig, _sign(part, secret)):
        raise PermissionError("bad token")
    try:
        payload = json.loads(_unb64(part))
        user, exp = payload["sub"], payload["exp"]
    except (ValueError, KeyError, TypeError):
        raise PermissionError("bad token") from None
    if now >= exp:
        raise PermissionError("expired")
    return user


def my_results(token, args, db, secret, now):
    try:
        user = read_token(token, secret, now)
    except PermissionError:
        return {"ok": False, "error": "sign in again"}
    if "user_id" in args or "user" in args:
        return {"ok": False, "error": "user_id is not an argument: results are always the signed-in learner's"}
    limit = args.get("limit", 5)
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 20:
        return {"ok": False, "error": "limit must be 1 to 20"}
    rows = [r for r in db if r["user"] == user]
    if "project" in args:
        needle = str(args["project"]).lower()
        rows = [r for r in rows if needle in r["project"].lower()]
    rows.sort(key=lambda r: r["project"])
    rows.sort(key=lambda r: r["date"], reverse=True)
    return {"ok": True, "total": len(rows),
            "results": [{"project": r["project"], "grade": r["grade"], "date": r["date"]} for r in rows[:limit]]}
