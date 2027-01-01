---
id: c04
title: "Using MCP from your own agent: connect, list, convert, route"
minutes: 60
---

## In plain words

Picture a receptionist in an office building with many companies. Visitors ask for things, and the receptionist knows which floor handles which request, gives each service a clear name on the board, and carries messages up and answers back down. When your code is the host, it is that receptionist: it collects the tool lists from every server, labels them so two tools called "search" do not get mixed up, and sends each call to the right server. The one thing to remember: the host decides which tools the model even sees, and which server each call goes to.

## Concept

Chat apps and IDEs are MCP hosts already, but you will often build the host yourself: a support agent, a research agent, a back-office tool. Then **your code** is the host. It starts or connects to each server, reads their tool lists, turns them into the tool format your model provider expects, passes the model's tool calls to the right server, and feeds the results back. It is the tool loop of Module 4.4, with the tool definitions and the tool code living in other programs.

## Deep dive

**Connecting with the SDK.** The Python SDK's `Client` takes either the command for a local stdio server or the URL of a remote one:

```python
# Needs the internet (and pip install "mcp[cli]")
import anyio
from mcp import Client, StdioServerParameters

orders = StdioServerParameters(command="python", args=["orders_server.py"], env={"ORDERS_DB": "orders.sqlite"})

async def main():
    async with Client(orders) as client:                 # or Client("https://tickets.example.com/mcp")
        listed = await client.list_tools()
        print([t.name for t in listed.tools])
        result = await client.call_tool("get_order", {"order_id": "A-1001"})
        print(result.is_error, result.content)

anyio.run(main)
```

Note the `env`: a stdio server does **not** inherit your whole environment. Pass only the variables it needs, which also keeps your other secrets away from it.

**Many servers, one tool list.** A real host connects to several servers, and their tool names can collide: two servers may both have `search`. The specification says clients should make names unambiguous, usually by **prefixing** them with the server's name (`orders__search`, `tickets__search`). Keep a table from the prefixed name back to the server and the original name so you can route calls.

**Converting to the provider's format.** An MCP tool definition maps almost one to one onto a provider's tool definition:

- Anthropic's Messages API: `{"name", "description", "input_schema"}`.
- OpenAI's Responses API: `{"type": "function", "name", "description", "parameters"}`.

The schema is the same JSON Schema in both. Check the provider's name rules: Anthropic and OpenAI tool names allow letters, digits, `_` and `-`, with a length limit (64 characters is the safe number; check the current docs), but **not dots**, which MCP allows. Prefixes make names longer, so watch the limit. Replace characters the provider rejects and keep the mapping.

**Choose what the model sees.** Do not hand every tool of every server to the model. More tools mean more tokens in every call and more chances to pick the wrong one. Allow-list the tools each agent needs, and keep the risky ones (anything with `destructiveHint`, anything that sends or pays) behind the policy gate and approvals of Module 4.4. Tool annotations can suggest which ones are risky, but your own list decides.

**Keep it fresh, safely.** When a server announces `list_changed`, list its tools again. Cache lists with the `ttlMs` the server gives. A changed description is a security event as well as a convenience; lesson 5 shows how to notice it.

**Resources and prompts.** Your host can also call `resources/list` and `resources/read` to load documents into context itself, and `prompts/get` to fill a prompt template the user picked. These are the host's decisions, not the model's.

**Timeouts and errors.** Put a timeout on every call, treat a crashed stdio server as "restart and retry", and pass `isError` results to the model as tool results it can read. Protocol errors are logged and shown to you, not to the model.

## Technical example

Merging two servers' tools with prefixes, converting them for Anthropic and routing a call:

```python
servers = {
    "orders": [{"name": "search", "description": "Search orders by email.",
                "inputSchema": {"type": "object", "properties": {"email": {"type": "string"}}, "required": ["email"]}}],
    "tickets": [{"name": "search", "description": "Search tickets by text.",
                 "inputSchema": {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]}},
                {"name": "tickets.create", "description": "Open a ticket.",
                 "inputSchema": {"type": "object", "properties": {"title": {"type": "string"}}}}],
}

def safe(name):
    return "".join(c if c.isalnum() or c in "_-" else "_" for c in name)

route, anthropic_tools = {}, []
for server, tools in servers.items():
    for t in tools:
        exposed = f"{server}__{safe(t['name'])}"
        route[exposed] = (server, t["name"])
        anthropic_tools.append({"name": exposed, "description": t["description"], "input_schema": t["inputSchema"]})

print(sorted(route))
call = {"name": "tickets__tickets_create", "input": {"title": "Late parcel"}}
server, original = route[call["name"]]
print(f"send tools/call {original!r} to {server} with {call['input']}")
```

It prints:

```text
['orders__search', 'tickets__search', 'tickets__tickets_create']
send tools/call 'tickets.create' to tickets with {'title': 'Late parcel'}
```

The model never sees the collision or the dot, and the server never sees the prefix.

## Real-life scenario

Your support agent connects to the orders server and a new knowledge-base server. Both have a tool called `search`. Without prefixes, the second list overwrites the first, and the model's "search for orders by email" call goes to the knowledge base, which returns nothing useful. With prefixes and a routing table, each call reaches the right server.

Later the knowledge-base team adds `delete_article` to their server. Your host only exposes allow-listed tools, so your agent never sees it.

**What if** your host passed every tool through automatically? The next server update would silently give your support agent the power to delete the knowledge base.

## Common mistakes

- Exposing every tool from every server to the model.
- Losing the mapping from prefixed names back to the server's own names.
- Forgetting that dots in MCP names are rejected by some providers.
- Passing the whole environment, with all its keys, to a stdio server.
- No timeout on tool calls, so one stuck server stalls the agent.

## Check yourself

1. Why do hosts prefix tool names from different servers?
2. What do you need to change when converting an MCP tool to OpenAI's format?
3. Who decides which of a server's tools the model may use?
4. What should the host do when a server announces that its tool list changed?
