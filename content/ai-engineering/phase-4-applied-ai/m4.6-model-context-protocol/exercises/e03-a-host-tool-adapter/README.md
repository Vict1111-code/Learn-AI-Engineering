# E03. A host's tool adapter: prefix, allow, convert and route

**Scenario.** Your support agent is an MCP host connected to three servers: orders, tickets and a knowledge base. Two of them have a tool called `search`, one uses dots in names, and the knowledge base has a `delete_article` tool your agent must never see. You write the layer between the servers' tool lists and the model provider: it gives every tool a unique, provider-safe name, keeps only allowed tools, converts them to the provider's format, and sends the model's calls back to the right server under the right name.

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `exposed_name(server, tool_name)`: return `f"{server}__{tool_name}"` with every character that is not a letter, a digit, `_` or `-` replaced by `_`. Raise `ValueError` if the result is longer than 64 characters.
- `merge(servers, allow=None)`: `servers` maps a server name to its list of MCP tool dicts (`name`, `description`, `inputSchema`). `allow` is `None` (keep every tool) or a set of **exposed** names to keep. Return `(tools, route)`:
  - `tools`: a list of dicts `{"name": <exposed>, "description": ..., "input_schema": ...}`, servers in sorted order and tools in their listed order;
  - `route`: a dict from exposed name to `(server, original_tool_name)`, only for the kept tools.
  - If two tools get the same exposed name (for example `kb.search` and `kb_search` on one server), raise `ValueError` naming it. Check every tool, allowed or not.
- `to_anthropic(tools)` and `to_openai(tools)`: convert `merge`'s tools to `{"name", "description", "input_schema"}` and `{"type": "function", "name", "description", "parameters"}`. Return new dicts; never change the input.
- `route_call(name, arguments, route)`: return `(server, original_name, arguments)` for a kept tool. For a name that is not in `route` (the model invented it, or it is a tool that was not allowed), raise `KeyError`.

**What if** `merge` silently kept the last of two tools with the same exposed name? The model would see one `kb_search`, and half its calls would go to a tool it never read the description of.
