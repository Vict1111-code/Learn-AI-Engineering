import json
from solution import parse_action

ALLOWED = {"get_order", "search_docs"}


def test_valid_call():
    out = json.dumps({"tool": "get_order", "args": {"order_id": "A1"}})
    assert parse_action(out, ALLOWED) == {"action": "call", "tool": "get_order", "args": {"order_id": "A1"}}


def test_missing_args_defaults_empty():
    out = json.dumps({"tool": "search_docs"})
    assert parse_action(out, ALLOWED) == {"action": "call", "tool": "search_docs", "args": {}}


def test_tool_not_allowed():
    out = json.dumps({"tool": "wire_money", "args": {}})
    assert parse_action(out, ALLOWED) == {"action": "refuse"}


def test_bad_json_refused():
    assert parse_action("not json {", ALLOWED) == {"action": "refuse"}


def test_not_an_object():
    assert parse_action(json.dumps(["get_order"]), ALLOWED) == {"action": "refuse"}


def test_args_wrong_type_refused():
    out = json.dumps({"tool": "get_order", "args": "oops"})
    assert parse_action(out, ALLOWED) == {"action": "refuse"}
