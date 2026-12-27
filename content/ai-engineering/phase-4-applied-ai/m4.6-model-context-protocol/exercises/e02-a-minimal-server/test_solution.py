import json

import pytest
from solution import ToolError, ToolServer

META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}
ORDERS = {"A-1001": {"status": "shipped", "eta": "2026-12-14"}}
SCHEMA = {"type": "object", "properties": {"order_id": {"type": "string"}, "verbose": {"type": "boolean"}},
          "required": ["order_id"], "additionalProperties": False}


def get_order(order_id, verbose=False):
    if order_id not in ORDERS:
        raise ToolError(f"No order {order_id}. Order ids look like A-1234.")
    return {"order_id": order_id, **ORDERS[order_id]}


def server():
    s = ToolServer("orders", "1.2.0", page_size=2)
    s.add_tool("get_order", "Look up an order.", SCHEMA, get_order)
    s.add_tool("ping", "Check the server.", {"type": "object", "properties": {}}, lambda: "pong")
    s.add_tool("orders.count", "Count orders.", {"type": "object", "properties": {"days": {"type": "integer"}}}, lambda days=7: f"{days}:12")
    s.add_tool("boom", "Always fails.", {"type": "object", "properties": {}}, lambda: 1 / 0)
    return s


def req(id_, method, **params):
    return {"jsonrpc": "2.0", "id": id_, "method": method, "params": {**params, "_meta": dict(META)}}


def test_add_tool_checks_names():
    s = ToolServer("x", "1")
    s.add_tool("a.b-c_1", "ok", {"type": "object"}, lambda: "")
    for bad in ["", "has space", "x" * 129, "slash/name"]:
        with pytest.raises(ValueError):
            s.add_tool(bad, "bad", {"type": "object"}, lambda: "")
    with pytest.raises(ValueError):
        s.add_tool("a.b-c_1", "again", {"type": "object"}, lambda: "")


def test_meta_is_required_on_every_request():
    s = server()
    r = s.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
    assert r["id"] == 1 and r["error"]["code"] == -32602 and "protocolVersion" in r["error"]["message"]
    r = s.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list",
                  "params": {"_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}}})
    assert r["error"]["code"] == -32602 and "clientCapabilities" in r["error"]["message"]


def test_unsupported_version():
    s = server()
    msg = req(3, "tools/list")
    msg["params"]["_meta"]["io.modelcontextprotocol/protocolVersion"] = "2024-11-05"
    r = s.handle(msg)
    assert r["error"]["code"] == -32022
    assert r["error"]["data"] == {"supported": ["2026-07-28"], "requested": "2024-11-05"}


def test_discover():
    r = server().handle(req("d", "server/discover"))["result"]
    assert r["resultType"] == "complete" and r["supportedVersions"] == ["2026-07-28"]
    assert r["capabilities"] == {"tools": {}}
    assert r["_meta"]["io.modelcontextprotocol/serverInfo"] == {"name": "orders", "version": "1.2.0"}


def test_list_in_pages():
    s = server()
    first = s.handle(req(4, "tools/list"))["result"]
    assert [t["name"] for t in first["tools"]] == ["get_order", "ping"]
    assert set(first["tools"][0]) == {"name", "description", "inputSchema"}
    second = s.handle(req(5, "tools/list", cursor=first["nextCursor"]))["result"]
    assert [t["name"] for t in second["tools"]] == ["orders.count", "boom"]
    assert "nextCursor" not in second and second["resultType"] == "complete"
    assert s.handle(req(6, "tools/list", cursor="not-mine"))["error"]["code"] == -32602


def test_call_success_and_structured_content():
    r = server().handle(req(7, "tools/call", name="get_order", arguments={"order_id": "A-1001"}))["result"]
    assert r["isError"] is False and r["resultType"] == "complete"
    assert r["structuredContent"] == {"order_id": "A-1001", "status": "shipped", "eta": "2026-12-14"}
    assert json.loads(r["content"][0]["text"]) == r["structuredContent"] and r["content"][0]["type"] == "text"
    r = server().handle(req(8, "tools/call", name="ping"))["result"]
    assert r["content"] == [{"type": "text", "text": "pong"}] and "structuredContent" not in r


def test_unknown_tool_is_a_protocol_error():
    r = server().handle(req(9, "tools/call", name="refund", arguments={}))
    assert r["error"] == {"code": -32602, "message": "Unknown tool: refund"}


@pytest.mark.parametrize("args,field", [({}, "order_id"), ({"order_id": 1001}, "order_id"),
                                        ({"order_id": "A-1", "verbose": 1}, "verbose"),
                                        ({"order_id": "A-1", "extra": 1}, "extra")])
def test_bad_arguments_are_tool_errors(args, field):
    r = server().handle(req(10, "tools/call", name="get_order", arguments=args))["result"]
    assert r["isError"] is True and field in r["content"][0]["text"]


def test_bool_is_not_an_integer_and_args_must_be_a_dict():
    s = server()
    assert s.handle(req(11, "tools/call", name="orders.count", arguments={"days": True}))["result"]["isError"] is True
    assert s.handle(req(12, "tools/call", name="orders.count", arguments={"days": 3}))["result"]["content"][0]["text"] == "3:12"
    assert s.handle(req(13, "tools/call", name="orders.count", arguments=[3]))["result"]["isError"] is True


def test_tool_failures():
    s = server()
    r = s.handle(req(14, "tools/call", name="get_order", arguments={"order_id": "A-9"}))["result"]
    assert r["isError"] is True and r["content"][0]["text"] == "No order A-9. Order ids look like A-1234."
    r = s.handle(req(15, "tools/call", name="boom"))["result"]
    assert r["isError"] is True and r["content"][0]["text"] == "Internal tool error"


def test_notifications_and_unknown_methods():
    s = server()
    assert s.handle({"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 1}}) is None
    assert s.handle(req(16, "resources/delete"))["error"]["code"] == -32601
