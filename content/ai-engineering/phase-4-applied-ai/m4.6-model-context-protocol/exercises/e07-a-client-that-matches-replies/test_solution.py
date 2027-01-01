from solution import Client

META = "io.modelcontextprotocol/protocolVersion"


def ok(id_, **result):
    return {"jsonrpc": "2.0", "id": id_, "result": {"resultType": "complete", **result}}


def test_requests_have_fresh_ids_and_metadata():
    c = Client()
    a = c.request("tools/list")
    params = {"name": "get_order", "arguments": {"order_id": "A-1001"}}
    b = c.request("tools/call", params)
    assert a["id"] == 1 and b["id"] == 2 and c.pending() == [1, 2]
    assert a["params"]["_meta"] == {META: "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {},
                                    "io.modelcontextprotocol/clientInfo": {"name": "support-host", "version": "1.0"}}
    assert b["params"]["name"] == "get_order" and "_meta" not in params        # the caller's dict is untouched


def test_notifications_wait_for_nothing():
    c = Client()
    n = c.notify("notifications/cancelled", {"requestId": 3})
    assert n == {"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 3}}
    assert c.pending() == []


def test_replies_out_of_order():
    c = Client()
    c.request("tools/call", {"name": "search_articles", "arguments": {"q": "refund"}})
    c.request("tools/call", {"name": "get_order", "arguments": {"order_id": "A-1001"}})
    second = ok(2, content=[{"type": "text", "text": "A-1001 shipped"}], isError=False)
    assert c.receive(second) == ("ok", second["result"])
    assert c.pending() == [1]
    assert c.receive(ok(1, content=[], isError=False))[0] == "ok" and c.pending() == []


def test_unexpected_replies_are_ignored():
    c = Client()
    c.request("tools/list")
    assert c.receive(ok(9, tools=[])) == ("unexpected", None)
    assert c.receive({"jsonrpc": "2.0", "method": "notifications/tools/list_changed"}) == ("unexpected", None)
    assert c.receive({"jsonrpc": "2.0", "id": 1}) == ("unexpected", None)
    assert c.pending() == [1]
    assert c.receive(ok(1, tools=[]))[0] == "ok"
    assert c.receive(ok(1, tools=[])) == ("unexpected", None)                   # answered twice


def test_tool_errors_and_protocol_errors():
    c = Client()
    c.request("tools/call", {"name": "get_order", "arguments": {"order_id": "A-9"}})
    c.request("tools/call", {"name": "refund", "arguments": {}})
    bad = ok(1, isError=True, content=[{"type": "text", "text": "No order A-9."},
                                       {"type": "image", "data": "..."}, {"type": "text", "text": "Ids look like A-1234."}])
    assert c.receive(bad) == ("tool_error", "No order A-9. Ids look like A-1234.")
    err = {"jsonrpc": "2.0", "id": 2, "error": {"code": -32602, "message": "Unknown tool: refund"}}
    assert c.receive(err) == ("error", (-32602, "Unknown tool: refund"))


def test_version_negotiation_retries_once_with_a_shared_version():
    c = Client(versions=("2026-07-28", "2025-11-25", "2025-06-18"))
    c.request("tools/call", {"name": "get_order", "arguments": {"order_id": "A-1001"}})
    reply = {"jsonrpc": "2.0", "id": 1, "error": {"code": -32022, "message": "Unsupported protocol version",
             "data": {"supported": ["2025-06-18", "2025-11-25"], "requested": "2026-07-28"}}}
    kind, again = c.receive(reply)
    assert kind == "retry" and c.version == "2025-11-25"
    assert again["id"] == 2 and again["params"]["_meta"][META] == "2025-11-25"
    assert again["method"] == "tools/call" and again["params"]["arguments"] == {"order_id": "A-1001"}
    assert c.pending() == [2]


def test_no_shared_version_is_an_error():
    c = Client(versions=("2026-07-28",))
    c.request("tools/list")
    reply = {"jsonrpc": "2.0", "id": 1, "error": {"code": -32022, "message": "Unsupported protocol version",
             "data": {"supported": ["2024-11-05"]}}}
    assert c.receive(reply) == ("error", (-32022, "Unsupported protocol version"))
    assert c.version == "2026-07-28" and c.pending() == []
