import base64
import binascii
import hmac
import json
import re

PATH = re.compile(r"/guests/(?P<name>[A-Za-z0-9_]+)")


def _reply(status, body, **extra):
    headers = {"Content-Type": "application/json", **extra}
    return {"status": status, "headers": headers, "body": json.dumps(body)}


def _authorised(headers, helpers):
    value = next((v for k, v in headers.items() if k.lower() == "authorization"), "")
    scheme, _, token = value.partition(" ")
    if scheme != "Basic" or not token:
        return False
    try:
        user, sep, password = base64.b64decode(token, validate=True).decode("utf-8").partition(":")
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return False
    if not sep or user not in helpers:
        return False
    return hmac.compare_digest(password.encode(), str(helpers[user]).encode())


def handle(request: dict, guests: dict, helpers: dict) -> dict:
    m = PATH.fullmatch(request.get("path") or "")
    if not m:
        return _reply(404, {"error": "not found"})
    name, method = m.group("name"), (request.get("method") or "").upper()
    try:
        if method == "GET":
            if name not in guests:
                return _reply(404, {"error": "guest not found"})
            return _reply(200, guests[name])
        if method == "POST":
            if not _authorised(request.get("headers") or {}, helpers):
                return _reply(401, {"error": "authorization required"}, **{"WWW-Authenticate": 'Basic realm="guests"'})
            try:
                data = json.loads(request.get("body") or "")
            except ValueError:
                data = None
            if not isinstance(data, dict):
                return _reply(400, {"error": "body must be a JSON object"})
            is_new = name not in guests
            guests[name] = data
            return _reply(201 if is_new else 200, data)
        return _reply(405, {"error": "method not allowed"}, Allow="GET, POST")
    except Exception:  # noqa: BLE001 - a server answers, it does not crash
        return _reply(500, {"error": "server failed"})
