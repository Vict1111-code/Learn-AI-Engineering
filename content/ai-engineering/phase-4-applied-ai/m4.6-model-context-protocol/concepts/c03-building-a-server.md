---
id: c03
title: "Building an MCP server: tools, descriptions, validation and testing"
minutes: 70
---

## In plain words

An MCP server is like a small shop counter with a short menu on the wall. The menu says what each item is and what you must tell the shopkeeper to get it, such as the size or the colour. A good counter has a few clear items, checks every order before it starts cooking, and explains plainly when it cannot serve one. The library you use writes the menu for you from your code, but you still decide what is on it. The one thing to remember: the hard part of a server is clear tools and careful checks, not the messages.

## Concept

An MCP server is a normal program with one job: answer MCP requests about a small, well-defined set of capabilities. You rarely write the JSON-RPC by hand. The official **Python SDK** (`pip install "mcp[cli]"`) turns decorated Python functions into tools, building the name, the description and the input schema from the function's name, docstring and type hints. Knowing what it generates, from lesson 2, is what lets you fix it when something goes wrong.

The hard part of a server is not the protocol. It is the same work as Module 4.4: choosing a few clear tools, describing them so a model uses them correctly, checking every input, and returning results and errors the model can act on.

## Deep dive

**A server with the SDK.** In version 2 of the Python SDK the class is `MCPServer` (older tutorials use `FastMCP`, the version 1 name):

```python
# Needs the internet (and pip install "mcp[cli]")
import logging
from mcp.server import MCPServer

logging.basicConfig(level=logging.INFO)   # logs go to stderr, never stdout
mcp = MCPServer("orders")

ORDERS = {"A-1001": {"status": "shipped", "eta": "2026-12-14"}}

@mcp.tool()
def get_order(order_id: str) -> dict:
    """Look up one order by its id (format A-1234). Returns status and expected delivery date.
    Use this when the customer gives an order number. Do not guess ids."""
    order = ORDERS.get(order_id)
    if order is None:
        raise ValueError(f"No order {order_id}. Order ids look like A-1234.")
    logging.info("get_order %s", order_id)
    return {"order_id": order_id, **order}

if __name__ == "__main__":
    mcp.run()                                   # stdio by default
    # mcp.run(transport="streamable-http", port=3001) serves http://127.0.0.1:3001/mcp
```

The SDK reads `order_id: str` into the input schema and the docstring into the description. An exception inside the tool comes back to the client as a result with `isError: true` and the message as text, which is what lesson 2 asked for. Run `uv run mcp dev server.py` to open the **MCP Inspector**, a web page where you can list the tools, call them by hand and see the raw messages. Use it before you connect any model.

**Never print to stdout over stdio.** Standard output **is** the protocol channel. A stray `print("debug")` lands in the middle of the JSON stream and the client fails to parse it. Use `logging`, which writes to standard error; the client may show or ignore it. (The protocol's own logging messages are deprecated in the current version for the same reason: stderr for stdio servers, OpenTelemetry for services.) The SDK redirects some output while serving, but an import-time print can still corrupt the stream.

**Design the tools for the model.** Everything from Module 4.4 lesson 2 applies, with one addition: you no longer know which application or model will use your server. So:

- Few, task-shaped tools (`get_order`, `search_orders`) rather than one per API endpoint.
- Names that say what they do, unique within the server.
- Descriptions that say **when** to use the tool, what the arguments look like, and what comes back. The description is the only documentation the model reads.
- Input schemas with types, `enum` for fixed choices, `required`, and limits (`maxLength`, `maximum`).
- Results that are short and structured; return an id or a summary, not a 2 MB dump. If you declare an `outputSchema`, return `structuredContent` that matches it.
- **Annotations** such as `readOnlyHint: true` or `destructiveHint: true` help hosts decide what needs approval, but a host must not trust them from a server it does not trust.

**Validate on the server.** The model will send wrong types, missing fields and made-up values, and a buggy client may too. The server checks every argument against its schema and its own rules (does this customer own this order?) before doing anything. The specification says servers **must** validate inputs, enforce access control and limit how often they are called.

**State lives in handles.** Because the current protocol is stateless, a server cannot remember "the cart we were building" from the connection. If a task spans several calls, the server returns an explicit handle (a cart id) and the client passes it back as an argument. Make handles random, not 1, 2, 3, and check that a handle belongs to the caller.

## Technical example

What a decorator like `@mcp.tool()` does, shown with the standard library: read the type hints and docstring into a tool definition.

```python
import inspect

TYPES = {str: "string", int: "integer", float: "number", bool: "boolean"}

def tool_definition(fn):
    sig = inspect.signature(fn)
    props, required = {}, []
    for name, p in sig.parameters.items():
        props[name] = {"type": TYPES[p.annotation]}
        if p.default is inspect.Parameter.empty:
            required.append(name)
    return {"name": fn.__name__, "description": inspect.getdoc(fn),
            "inputSchema": {"type": "object", "properties": props, "required": required}}

def search_orders(email: str, limit: int = 5) -> list:
    """Find a customer's most recent orders by email address."""

d = tool_definition(search_orders)
print(d["name"], "|", d["description"])
print(d["inputSchema"]["properties"])
print("required:", d["inputSchema"]["required"])
```

It prints:

```text
search_orders | Find a customer's most recent orders by email address.
{'email': {'type': 'string'}, 'limit': {'type': 'integer'}}
required: ['email']
```

`limit` has a default, so it is optional. Notice what is missing: no `maximum` on `limit`, no format for `email`. The SDK can only write what your type hints say, so a careful server adds limits and checks them.

## Real-life scenario

Your orders server works in the Inspector, but in the coding assistant every call fails with a parse error. The server's logs show nothing wrong. You find a `print(order)` left in `get_order` for debugging. Over stdio, that line went into the protocol stream. You replace it with `logging.info`, and the calls work.

A week later the help-desk model keeps calling `search_orders` with `limit=500` and timing out. You add `maximum: 20` to the schema, clamp it in the code, and say "at most 20" in the description.

**What if** the server is later moved to Streamable HTTP? Stray prints stop breaking the protocol, but now anyone who can reach the URL can call it. It needs authorization, covered in lesson 5.

## Common mistakes

- `print` in a stdio server.
- Docstrings written for programmers ("wrapper around /v2/orders") instead of for the model ("use this when...").
- Trusting the schema alone. The model can still send an order id that belongs to another customer.
- Returning whole database rows. Every token of a tool result is paid for and read by the model.
- Using guessable handles such as `cart-1`.

## Check yourself

1. Where should a stdio server write its logs, and why?
2. What does the SDK build the input schema from?
3. A tool should fail when an order does not exist. How should that failure reach the model?
4. Why must a server validate input that already matched the JSON schema?
