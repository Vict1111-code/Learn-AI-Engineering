---
id: c01
title: "Why MCP exists: one protocol between AI apps and the tools they use"
minutes: 55
---

## In plain words

Before phone chargers used one shape of plug, every phone needed its own charger, and every house had a drawer full of cables. MCP is the one shape of plug for AI applications. A company wraps its system, like an order database, once as an MCP server, and every AI application that speaks MCP can use it without a new cable. It is not a product or a model; it is an agreement about the shape of the messages. The one thing to remember: MCP turns many one-off connections into one server per system and one client per application.

## Concept

In Module 4.4 you wrote tools for one model provider inside one application: a Python function, a JSON schema describing it, and a loop that ran the function when the model asked. That works until a second application needs the same tool. The help-desk bot, the internal coding assistant and the analyst's chat app all want "look up an order". Without a shared standard, each one gets its own copy of the wrapper, with its own schema format, its own authentication and its own bugs.

Multiply that out. With **N** AI applications and **M** systems they need to reach (a database, a ticket tracker, a file store, a calendar), you end up writing and maintaining about **N × M** small integrations. The **Model Context Protocol (MCP)** turns this into **N + M**: each system is wrapped once as an **MCP server**, each application learns to speak MCP once as an **MCP client**, and any client can use any server. The usual comparison is USB-C: the laptop and the monitor do not need to know about each other, only about the port.

MCP is an open protocol, first published by Anthropic in November 2024 and now developed in the open with many companies. It is not a model, a library or a hosted service. It is a written specification of the messages two programs send each other, so it works with any model provider and any programming language.

## Deep dive

**Three roles.** The specification names three parts:

- The **host** is the application the person uses: a chat app, an IDE, your own agent. It owns the model, the conversation and the decisions about what is allowed.
- A **client** is a connector inside the host. Each client talks to exactly one server. A host with three servers runs three clients.
- A **server** is a program that exposes capabilities: a GitHub server, a Postgres server, your company's order-lookup server.

The host is in charge. It decides which servers are connected, which tools the model sees, and whether a tool call needs a person's approval. A server never sees the whole conversation, only the requests sent to it. This split is a security feature: a weather server should not learn what the user said about their health.

**What a server offers.** Servers expose three kinds of things, and the difference is **who decides to use them**:

1. **Tools** are actions the **model** chooses to call: `search_orders`, `create_ticket`, `run_query`. They are the MCP version of Module 4.4's function calling.
2. **Resources** are data the **application** chooses to read and put in context: a file, a database schema, a log. They are identified by a URI such as `file:///docs/refunds.md`.
3. **Prompts** are templates the **user** chooses, often shown as slash commands: "/summarise-incident" filled in with an incident id.

Clients can also offer features back. The most important one is **elicitation**: a server can ask, through the host, for something only the user can provide ("Which of these two accounts did you mean?"). The host shows the question and the user answers; the server never talks to the user directly. Older versions of the protocol also had **sampling** (a server asking the host's model for a completion) and **roots** (the host telling a server which folders it may use). The current version deprecates both: pass folders as tool arguments or configuration, and have servers call a model provider directly if they need one. You will still see them in older tutorials.

**Two transports.** The messages are the same everywhere; the way they travel differs.

- **stdio**: the host starts the server as a local subprocess and they exchange one JSON message per line over standard input and output. Simple, fast, and nothing is exposed on the network. It suits tools on the user's own machine, like a file-system server.
- **Streamable HTTP**: the server runs as a web service and the client sends HTTP requests to one endpoint (often `/mcp`). It suits shared, remote servers, and it is where authorization (OAuth) comes in.

**What MCP does not do.** It does not make a tool safe, decide when a tool should be used, or check that a server tells the truth. A badly described tool is still badly described, and a malicious server is still malicious. Lesson 5 is about that.

## Technical example

The arithmetic of integrations, and what the host knows about its servers:

```python
apps = ["help-desk bot", "coding assistant", "analyst chat"]
systems = ["orders db", "ticket tracker", "file store", "calendar", "crm"]

without_mcp = len(apps) * len(systems)
with_mcp = len(apps) + len(systems)
print(f"custom integrations: {without_mcp}, with MCP: {with_mcp}")

host = {
    "orders": {"transport": "stdio", "tools": ["search_orders", "get_order"]},
    "tickets": {"transport": "streamable-http", "tools": ["create_ticket", "search_tickets"]},
}
clients = len(host)
tools = sum(len(s["tools"]) for s in host.values())
print(f"one host, {clients} clients, {tools} tools offered to the model")
```

It prints:

```text
custom integrations: 15, with MCP: 8
one host, 2 clients, 4 tools offered to the model
```

## Real-life scenario

Your company has three AI applications and each one has its own "order lookup" tool. A customer complains that the help-desk bot showed an old delivery date while the analyst's chat showed the right one. You find that one copy of the tool reads a stale cache. The fix is made in one copy and forgotten in the other two.

The team moves the lookup into a single **orders MCP server**. Each application connects to it as a client. The cache bug is fixed once, logging and access control live in one place, and a fourth application next month gets the tool by adding one line of configuration.

**What if** the server also had a `refund_order` tool? Every connected application would now offer refunds to its model. Connecting a server is a decision about **all** of its tools, so the host should allow only the tools each application needs.

## Common mistakes

- Thinking MCP replaces function calling. It standardises **where tools come from**; the model still calls them through your provider's tool-calling API.
- Building an MCP server for a tool only one application will ever use. A plain function is simpler.
- Treating "connected to a server" as "trusted". The host decides what the model may do with each tool.
- Mixing up tools and resources. If the application should always load the data, it is a resource; if the model should decide, it is a tool.

## Check yourself

1. Name the three roles in MCP. Which one decides whether a tool call needs approval?
2. Who chooses to use a tool, a resource and a prompt?
3. When would you pick stdio over Streamable HTTP?
4. Why does MCP turn N × M integrations into N + M?
