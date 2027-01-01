---
id: c02
title: "The protocol: JSON-RPC messages, versions, listing and calling tools"
minutes: 70
---

## In plain words

Think of a waiter with an order pad. Each order gets a number, and when the kitchen sends food out, it carries the same number so the waiter knows which table it is for. Some notes to the kitchen, like "table 4 has left", need no reply at all. MCP messages work the same way: requests with a number, replies with the same number, and notices with no number that must never be answered. The one thing to remember: a problem with the order itself is a protocol error, but "we have run out of rice" is a normal reply the model should read and work around.

## Concept

Under every MCP SDK there are only a few kinds of messages, and once you can read them you can debug any server. MCP uses **JSON-RPC 2.0**, a small, old standard for remote calls in JSON. There are three message types:

- A **request** has `jsonrpc: "2.0"`, an `id`, a `method` and optional `params`. It expects an answer.
- A **response** carries the same `id` and either a `result` or an `error`, never both.
- A **notification** has a `method` but **no `id`**. It expects no answer, and the receiver must not send one.

The `id` is how a client matches answers to questions when several are in flight. In MCP it must be a string or a number, never `null`, and must not repeat an id that is still waiting for an answer.

## Deep dive

**Versions and the two eras.** MCP versions are dates, such as `2025-11-25` and `2026-07-28`. Older versions (up to `2025-11-25`) began every connection with a handshake: the client sent `initialize` with its version and capabilities, the server answered with its own, and the client confirmed with `notifications/initialized`. The connection then had state.

The current version is **stateless**. There is no handshake. Instead, **every request carries its own metadata** in `params._meta`:

- `io.modelcontextprotocol/protocolVersion` (required), for example `"2026-07-28"`;
- `io.modelcontextprotocol/clientCapabilities` (required), what this client supports;
- `io.modelcontextprotocol/clientInfo` (recommended), the client's name and version.

A request missing a required field is rejected with error `-32602`. If the server does not speak the requested version it answers with **`-32022` (UnsupportedProtocolVersion)** and lists the versions it does support. A client can also ask up front with **`server/discover`**, which every modern server must implement; it returns `supportedVersions`, `capabilities` and `instructions`. Statelessness matters in production: any server instance behind a load balancer can answer any request, and a crashed stdio server can simply be restarted. You will meet both eras for a while, so SDKs and good clients handle both.

**Listing tools.** `tools/list` returns the tools a server offers. Each tool has a `name` (1 to 128 characters of letters, digits, `_`, `-` and `.`), a `description` for the model, and an `inputSchema` (JSON Schema). It may also have a `title` for people, an `outputSchema`, and `annotations` such as `readOnlyHint` or `destructiveHint`. Long lists come in pages with a `nextCursor`. Results in the current version carry `resultType: "complete"`.

**Calling a tool.** `tools/call` sends `name` and `arguments`. The result has `content`, a list of blocks (`{"type": "text", "text": "..."}`, images and others), optional `structuredContent` that matches the `outputSchema`, and **`isError`**.

**Two kinds of failure.** This is the part people get wrong:

- A **protocol error** is a JSON-RPC `error`: the request itself was bad. Unknown method `-32601`, invalid params (including an unknown tool name) `-32602`, unparseable JSON `-32700`, invalid request `-32600`, server bug `-32603`.
- A **tool execution error** is a normal `result` with `isError: true`: the request was fine, but the tool failed ("order not found", "the payments API timed out"). The model **sees** this result and can recover, by fixing an argument or trying another tool, exactly like the error results of Module 4.4.

Rule of thumb: if the model should read it and adjust, it is `isError`. If the client sent something no tool could ever accept, it is a protocol error.

**Change notifications.** When a server's tool list changes, it can announce `notifications/tools/list_changed` (in the current version, to clients that asked with `subscriptions/listen`). The client then lists the tools again. Lesson 5 explains why a changed tool deserves a second look before the model sees it.

## Technical example

Building a modern request, and telling the two kinds of failure apart in replies:

```python
import json

def request(id_, method, params=None):
    params = dict(params or {})
    params["_meta"] = {
        "io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientCapabilities": {},
        "io.modelcontextprotocol/clientInfo": {"name": "helpdesk-host", "version": "0.1"},
    }
    return {"jsonrpc": "2.0", "id": id_, "method": method, "params": params}

msg = request(7, "tools/call", {"name": "get_order", "arguments": {"order_id": "A-1001"}})
line = json.dumps(msg)
print(len(line.splitlines()), "line,", msg["params"]["name"])

def describe(reply):
    if "error" in reply:
        return f"protocol error {reply['error']['code']}: {reply['error']['message']}"
    result = reply["result"]
    text = " ".join(b["text"] for b in result["content"] if b["type"] == "text")
    return ("tool error: " if result.get("isError") else "ok: ") + text

print(describe({"jsonrpc": "2.0", "id": 7, "result": {"resultType": "complete",
      "content": [{"type": "text", "text": "A-1001 shipped on 12 Dec"}], "isError": False}}))
print(describe({"jsonrpc": "2.0", "id": 8, "result": {"resultType": "complete",
      "content": [{"type": "text", "text": "No order A-9999"}], "isError": True}}))
print(describe({"jsonrpc": "2.0", "id": 9, "error": {"code": -32602, "message": "Unknown tool: refund"}}))
```

It prints:

```text
1 line, get_order
ok: A-1001 shipped on 12 Dec
tool error: No order A-9999
protocol error -32602: Unknown tool: refund
```

The JSON fits on one line, which matters: over stdio, each message is exactly one line.

## Real-life scenario

A teammate's server returns a JSON-RPC error whenever an order is not found. In testing, the agent stops dead every time a customer types a wrong order number, because the client treats a protocol error as a broken connection and gives up. You change the server to return `isError: true` with "No order A-9999. Order numbers look like A-1234." The model reads it, asks the customer to check the number, and the conversation goes on.

**What if** the server returned `isError: true` for an unknown tool name too? The model would keep inventing tool names and the server would keep politely saying no. A name that does not exist is the client's bug, so it stays a protocol error (`-32602`) that shows up in your logs.

## Common mistakes

- Replying to a notification. Notifications have no `id`, so there is nothing to reply to.
- Writing pretty-printed, multi-line JSON over stdio. One message per line.
- Using protocol errors for business failures, which hides them from the model.
- Assuming a connection remembers anything in the current version. Every request carries its own version and capabilities.

## Check yourself

1. How do you tell a request from a notification?
2. Which fields must be in `_meta` on every request in the current version?
3. A tool times out calling a payments API. Protocol error or `isError`? Why?
4. What does a server answer when it does not support the client's protocol version?
