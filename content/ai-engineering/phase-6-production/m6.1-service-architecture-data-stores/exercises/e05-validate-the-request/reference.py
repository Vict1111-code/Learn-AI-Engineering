import re

ROUTE = re.compile(r"^/conversations/([A-Za-z0-9_-]+)/messages$")


def error(status, message):
    return status, {"error": message}


def validate_message(request, keys, conversations, max_chars=4000):
    """Check a request to POST /conversations/{id}/messages, in a fixed order."""
    if not isinstance(request, dict):
        return error(400, "bad request")
    match = ROUTE.match(str(request.get("path", "")))
    if not match:
        return error(404, "not found")
    if request.get("method") != "POST":
        return error(405, "method not allowed")
    headers = request.get("headers") or {}
    auth = ""
    if isinstance(headers, dict):
        for name, value in headers.items():
            if str(name).lower() == "authorization":
                auth = str(value)
    caller = keys.get(auth[len("Bearer "):]) if auth.startswith("Bearer ") else None
    if caller is None:
        return error(401, "unauthorized")
    conv = conversations.get(match.group(1))
    if conv is None or conv["tenant"] != caller["tenant"] or conv["user"] != caller["user"]:
        return error(404, "not found")
    body = request.get("json")
    if not isinstance(body, dict) or not isinstance(body.get("content"), str):
        return error(422, "invalid body")
    content = body["content"].strip()
    if not content:
        return error(422, "empty message")
    if len(content) > max_chars:
        return error(413, "message too long")
    return 200, {"tenant": caller["tenant"], "user": caller["user"],
                 "conversation": match.group(1), "content": content}


def safe(handler):
    """Wrap a handler so that no exception, and no exception text, reaches the caller."""
    def wrapped(request):
        try:
            return handler(request)
        except (KeyError, TypeError, ValueError):
            return error(400, "bad request")
        except Exception:
            return error(500, "internal error")
    return wrapped
