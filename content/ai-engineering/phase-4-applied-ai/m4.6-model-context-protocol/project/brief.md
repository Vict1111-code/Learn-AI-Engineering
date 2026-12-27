# Project: An MCP Server for the Help Centre, and an Agent That Uses It Safely

## The real problem

Your company's help centre answers the same questions every day: where is my order, how do refunds work, can I change my address. Three teams want an AI assistant that can answer them: the website chat, the support agents' internal tool and the operations dashboard. Last quarter each team wrote its own order-lookup code, and one of them showed customers other people's orders for a day. This time the help centre is exposed **once**, as an MCP server, with access control in one place, and each application connects to it as a client. You build the server, connect your own agent to it, and write the security review the platform team will read before any other team is allowed to connect.

## What you get

From the project files:

- `make_helpcentre.py` writes `articles.json` (20 help articles), `orders.json` (40 orders, each with an owner email) and `customers.json`. One article, A-019, contains an instruction aimed at AI models. Your server returns it as data; your agent must not follow it.
- `mcp_smoke.py` starts any stdio MCP server and checks it with no SDK: one JSON message per stdout line, `server/discover` (or the legacy `initialize`), paged `tools/list`, tool names, descriptions and schemas, unknown tools as protocol errors, and any calls you ask for.

## What you build

### Part A: the server

- An MCP server (the official Python SDK, `pip install "mcp[cli]"`, or your own E01 and E02 code) with **three to five task-shaped tools**, for example `search_articles`, `get_article`, `list_my_orders` and `get_order`. Optionally expose the articles as **resources** too.
- Descriptions written for a model: when to use the tool, the argument formats, what comes back. Input schemas with types, limits and `required`.
- **Access control in the server**: the signed-in customer's email comes from the server's configuration (an environment variable for stdio, the verified token for HTTP), **never from a tool argument**. `get_order` for another customer's order returns `isError` "No order O-1234 on your account", exactly like an order that does not exist, so ids cannot be probed.
- Business failures as `isError` results the model can act on; unknown tools and malformed requests as protocol errors.
- Logs to stderr, including every tool call with its arguments (no customer data beyond the order id) and its outcome.
- `python mcp_smoke.py --call ... -- <your server command>` passes with zero failures, and you include the output in the README.

### Part B: the agent as a host

- Your Module 4.4 or 4.5 agent connects to the server as an MCP client, lists its tools, converts them to your provider's format with prefixed, provider-safe names (E03) and routes calls back.
- An allow-list in the host decides which tools the model sees.
- **Pinning** (E04): the host stores the fingerprints of the tools a person approved and refuses to expose a tool whose fingerprint changed or that is flagged, until it is approved again. Show this working by editing a description and running the agent.
- A timeout on every call, and a restart of the stdio server if it dies.

### Part C: tests and the security review

- Offline tests (pytest, no network, no API key, a scripted model): access control (customer A cannot read customer B's order through any tool), `isError` for a missing order, an unknown tool as a protocol error, the pin check rejecting a changed description, and the agent not acting on article A-019.
- `SECURITY.md`, one to two pages: what each tool can reach; who the server trusts and why; how the customer identity reaches the server; what happens with A-019; what an attacker could do with a stolen token for this server and how you limit it; what you would add before serving it over Streamable HTTP (OAuth with audience checks, no token passthrough, rate limits).

## Out of scope

Deploying a remote server, real OAuth (describe it in SECURITY.md instead), and a web interface.

## Hints

- Start with the smoke script and one tool. Add tools only when the agent needs them.
- Make "not yours" and "does not exist" the same answer.
- Read your tools' descriptions as if you were the model and had nothing else to go on.
