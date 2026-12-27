from solution import dispatch

ALLOWED = {
    "get_order": lambda order_id: f"order {order_id}",
    "echo": lambda text: text,
}


def test_allowed_runs():
    assert dispatch("get_order", {"order_id": "A1"}, ALLOWED) == {"ok": True, "result": "order A1"}


def test_unknown_refused():
    assert dispatch("wire_money", {"to": "x"}, ALLOWED) == {"ok": False, "error": "tool not allowed"}


def test_unknown_runs_nothing():
    marks = []
    allowed = {"note": lambda: marks.append("ran")}
    dispatch("other", {}, allowed)
    assert marks == []          # nothing ran for an unknown tool


def test_args_passed_as_keywords():
    assert dispatch("echo", {"text": "hi"}, ALLOWED) == {"ok": True, "result": "hi"}
