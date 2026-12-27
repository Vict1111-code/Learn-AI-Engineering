import pytest
from solution import (calls_from_anthropic, calls_from_openai, done, results_for_anthropic, results_for_openai,
                      to_anthropic, to_openai)

SCHEMA = {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"], "additionalProperties": False}
TOOLS = [{"name": "get_order_status", "description": "Look up one order.", "schema": SCHEMA}]

OPENAI_RESPONSE = {"output": [
    {"type": "reasoning", "id": "rs_1", "summary": []},
    {"type": "function_call", "id": "fc_1", "call_id": "call_A", "name": "get_order_status", "arguments": '{"order_id": "ORD-554433"}'},
    {"type": "function_call", "id": "fc_2", "call_id": "call_B", "name": "get_order_status", "arguments": '{"order_id": "ORD-120934"}'},
]}
ANTHROPIC_RESPONSE = {"stop_reason": "tool_use", "content": [
    {"type": "text", "text": "Let me check both orders."},
    {"type": "tool_use", "id": "toolu_1", "name": "get_order_status", "input": {"order_id": "ORD-554433"}},
]}


def test_definitions():
    assert to_openai(TOOLS) == [{"type": "function", "name": "get_order_status", "description": "Look up one order.",
                                 "parameters": SCHEMA, "strict": True}]
    assert to_anthropic(TOOLS) == [{"name": "get_order_status", "description": "Look up one order.", "input_schema": SCHEMA}]


def test_reading_calls():
    assert calls_from_openai(OPENAI_RESPONSE) == [
        {"id": "call_A", "name": "get_order_status", "args": {"order_id": "ORD-554433"}},
        {"id": "call_B", "name": "get_order_status", "args": {"order_id": "ORD-120934"}}]
    assert calls_from_anthropic(ANTHROPIC_RESPONSE) == [
        {"id": "toolu_1", "name": "get_order_status", "args": {"order_id": "ORD-554433"}}]


def test_bad_json_names_the_call():
    bad = {"output": [{"type": "function_call", "call_id": "call_X", "name": "get_order_status", "arguments": "{oops"}]}
    with pytest.raises(ValueError, match="call_X"):
        calls_from_openai(bad)


def test_results():
    res = [{"id": "call_A", "content": '{"status": "out for delivery"}', "is_error": False},
           {"id": "call_B", "content": "tracking service down", "is_error": True}]
    assert results_for_openai(res) == [
        {"type": "function_call_output", "call_id": "call_A", "output": '{"status": "out for delivery"}'},
        {"type": "function_call_output", "call_id": "call_B", "output": "ERROR: tracking service down"}]
    msg = results_for_anthropic(res)
    assert msg["role"] == "user" and [b["tool_use_id"] for b in msg["content"]] == ["call_A", "call_B"]
    assert msg["content"][1] == {"type": "tool_result", "tool_use_id": "call_B", "content": "tracking service down", "is_error": True}


def test_done():
    assert done("openai", OPENAI_RESPONSE) is False
    assert done("openai", {"output": [{"type": "message", "content": [{"type": "output_text", "text": "Hi"}]}]}) is True
    assert done("anthropic", ANTHROPIC_RESPONSE) is False
    assert done("anthropic", {"stop_reason": "end_turn", "content": [{"type": "text", "text": "Hi"}]}) is True
    assert done("anthropic", {"stop_reason": "tool_use", "content": []}) is False
