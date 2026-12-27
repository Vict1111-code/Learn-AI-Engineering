from solution import audit


def test_structure():
    r = audit("u1", "get_order", {"order_id": "A1"}, "auto", "ok")
    assert r == {"user": "u1", "tool": "get_order",
                 "args": {"order_id": "A1"}, "decision": "auto", "outcome": "ok"}


def test_redacts_token():
    r = audit("u1", "call", {"auth": "token=abc123"}, "auto", "ok")
    assert r["args"]["auth"] == "token: [redacted]"
    assert "abc123" not in r["args"]["auth"]


def test_redacts_password_and_api_key():
    r = audit("u1", "call", {"a": "password: hunter2", "b": "API_KEY=zzz"}, "auto", "ok")
    assert "[redacted]" in r["args"]["a"] and "hunter2" not in r["args"]["a"]
    assert "[redacted]" in r["args"]["b"] and "zzz" not in r["args"]["b"]


def test_ordinary_value_untouched():
    r = audit("u1", "search", {"query": "refunds"}, "auto", "ok")
    assert r["args"]["query"] == "refunds"
