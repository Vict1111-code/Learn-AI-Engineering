import json


class InvalidParams(Exception):
    pass


def _good_id(value):
    return isinstance(value, (str, int)) and not isinstance(value, bool)


def classify(msg):
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return "invalid"
    if "method" in msg:
        if not isinstance(msg["method"], str):
            return "invalid"
        if "id" not in msg:
            return "notification"
        return "request" if _good_id(msg["id"]) else "invalid"
    if "id" in msg and (("result" in msg) != ("error" in msg)):
        return "response"
    return "invalid"


def _error(id_, code, message):
    return json.dumps({"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": message}})


def handle_line(line, methods):
    try:
        msg = json.loads(line)
    except (json.JSONDecodeError, TypeError):
        return _error(None, -32700, "Parse error")
    kind = classify(msg)
    if kind == "notification":
        fn = methods.get(msg["method"])
        if fn is not None:
            try:
                fn(msg.get("params") or {})
            except Exception:  # noqa: BLE001 - notifications never get a reply
                pass
        return None
    if kind == "response":
        return None
    if kind == "invalid":
        id_ = msg.get("id") if isinstance(msg, dict) and _good_id(msg.get("id")) else None
        return _error(id_, -32600, "Invalid request")
    fn = methods.get(msg["method"])
    if fn is None:
        return _error(msg["id"], -32601, "Method not found")
    try:
        result = fn(msg.get("params") or {})
    except InvalidParams as e:
        return _error(msg["id"], -32602, str(e))
    except Exception:  # noqa: BLE001
        return _error(msg["id"], -32603, "Internal error")
    return json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": result})
