import json

from solution import InvalidParams, classify, handle_line


def methods():
    seen = []

    def echo(params):
        return {"resultType": "complete", "echo": params.get("text", "")}

    def strict(params):
        if "order_id" not in params:
            raise InvalidParams("order_id is required")
        return {"resultType": "complete"}

    def broken(params):
        raise RuntimeError("database password is hunter2")

    def note(params):
        seen.append(params)
        raise RuntimeError("notification handlers may fail")

    return {"echo": echo, "strict": strict, "broken": broken, "notifications/cancelled": note}, seen


def test_classify():
    assert classify({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) == "request"
    assert classify({"jsonrpc": "2.0", "id": "a", "method": "x", "params": {}}) == "request"
    assert classify({"jsonrpc": "2.0", "method": "notifications/cancelled"}) == "notification"
    assert classify({"jsonrpc": "2.0", "id": 1, "result": {}}) == "response"
    assert classify({"jsonrpc": "2.0", "id": 1, "error": {"code": 1, "message": "x"}}) == "response"
    assert classify({"jsonrpc": "2.0", "id": None, "method": "x"}) == "invalid"
    assert classify({"jsonrpc": "2.0", "id": True, "method": "x"}) == "invalid"
    assert classify({"jsonrpc": "1.0", "id": 1, "method": "x"}) == "invalid"
    assert classify({"jsonrpc": "2.0", "id": 1, "result": {}, "error": {}}) == "invalid"
    assert classify({"jsonrpc": "2.0", "id": 1, "method": 5}) == "invalid"
    assert classify([1, 2]) == "invalid"


def test_success_is_one_line_with_same_id():
    m, _ = methods()
    out = handle_line('{"jsonrpc": "2.0", "id": "r-9", "method": "echo", "params": {"text": "hi"}}', m)
    assert isinstance(out, str) and "\n" not in out
    assert json.loads(out) == {"jsonrpc": "2.0", "id": "r-9", "result": {"resultType": "complete", "echo": "hi"}}


def test_missing_params_become_empty_dict():
    m, _ = methods()
    assert json.loads(handle_line('{"jsonrpc": "2.0", "id": 1, "method": "echo"}', m))["result"]["echo"] == ""


def test_parse_error():
    m, _ = methods()
    reply = json.loads(handle_line('{"jsonrpc": "2.0", "id": 1, "method":', m))
    assert reply == {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}


def test_invalid_request_keeps_a_readable_id():
    m, _ = methods()
    assert json.loads(handle_line('{"jsonrpc": "1.0", "id": 4, "method": "echo"}', m))["error"]["code"] == -32600
    assert json.loads(handle_line('{"jsonrpc": "1.0", "id": 4, "method": "echo"}', m))["id"] == 4
    assert json.loads(handle_line('[1, 2, 3]', m))["id"] is None
    assert json.loads(handle_line('{"jsonrpc": "2.0", "id": null, "method": "echo"}', m))["id"] is None


def test_method_not_found():
    m, _ = methods()
    reply = json.loads(handle_line('{"jsonrpc": "2.0", "id": 2, "method": "tools/destroy"}', m))
    assert reply["id"] == 2 and reply["error"] == {"code": -32601, "message": "Method not found"}


def test_invalid_params_and_internal_error():
    m, _ = methods()
    r = json.loads(handle_line('{"jsonrpc": "2.0", "id": 3, "method": "strict", "params": {}}', m))
    assert r["error"] == {"code": -32602, "message": "order_id is required"}
    r = json.loads(handle_line('{"jsonrpc": "2.0", "id": 5, "method": "broken"}', m))
    assert r["error"] == {"code": -32603, "message": "Internal error"}
    assert "hunter2" not in json.dumps(r)


def test_notifications_and_responses_get_no_reply():
    m, seen = methods()
    assert handle_line('{"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 3}}', m) is None
    assert seen == [{"requestId": 3}]
    assert handle_line('{"jsonrpc": "2.0", "method": "notifications/unknown"}', m) is None
    assert handle_line('{"jsonrpc": "2.0", "id": 1, "result": {}}', m) is None
