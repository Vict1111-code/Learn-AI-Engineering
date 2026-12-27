import copy

import pytest
from solution import exposed_name, merge, route_call, to_anthropic, to_openai

S = {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]}
SERVERS = {
    "tickets": [{"name": "search", "description": "Search tickets.", "inputSchema": S},
                {"name": "tickets.create", "description": "Open a ticket.", "inputSchema": {"type": "object"}}],
    "orders": [{"name": "search", "description": "Search orders.", "inputSchema": S},
               {"name": "get_order", "description": "One order.", "inputSchema": {"type": "object"}}],
    "kb": [{"name": "search", "description": "Search articles.", "inputSchema": S},
           {"name": "delete_article", "description": "Delete an article.", "inputSchema": {"type": "object"}}],
}


def test_exposed_name():
    assert exposed_name("orders", "search") == "orders__search"
    assert exposed_name("tickets", "tickets.create") == "tickets__tickets_create"
    assert exposed_name("my server", "café/v2") == "my_server__caf__v2"
    assert len(exposed_name("s", "x" * 61)) == 64
    with pytest.raises(ValueError):
        exposed_name("s", "x" * 62)


def test_merge_everything():
    tools, route = merge(SERVERS)
    assert [t["name"] for t in tools] == ["kb__search", "kb__delete_article", "orders__search",
                                         "orders__get_order", "tickets__search", "tickets__tickets_create"]
    assert route["tickets__tickets_create"] == ("tickets", "tickets.create")
    assert tools[2] == {"name": "orders__search", "description": "Search orders.", "input_schema": S}


def test_merge_with_allow_list():
    allow = {"orders__search", "orders__get_order", "kb__search", "tickets__tickets_create"}
    tools, route = merge(SERVERS, allow)
    names = [t["name"] for t in tools]
    assert "kb__delete_article" not in names and "kb__delete_article" not in route
    assert set(route) == allow and len(tools) == 4


def test_collisions_are_errors_even_when_not_allowed():
    servers = {"kb": [{"name": "kb.search", "description": "a", "inputSchema": S},
                      {"name": "kb_search", "description": "b", "inputSchema": S}]}
    with pytest.raises(ValueError) as e:
        merge(servers, allow={"kb__kb_search"})
    assert "kb__kb_search" in str(e.value)


def test_conversions_do_not_change_input():
    tools, _ = merge(SERVERS, {"orders__search"})
    before = copy.deepcopy(tools)
    a, o = to_anthropic(tools), to_openai(tools)
    assert a == [{"name": "orders__search", "description": "Search orders.", "input_schema": S}]
    assert o == [{"type": "function", "name": "orders__search", "description": "Search orders.", "parameters": S}]
    a[0]["name"] = "changed"
    o[0]["name"] = "changed"
    assert tools == before


def test_route_call():
    _, route = merge(SERVERS, {"tickets__tickets_create", "orders__search"})
    assert route_call("tickets__tickets_create", {"title": "Late"}, route) == ("tickets", "tickets.create", {"title": "Late"})
    for bad in ["kb__delete_article", "search", "orders__refund"]:
        with pytest.raises(KeyError):
            route_call(bad, {}, route)
