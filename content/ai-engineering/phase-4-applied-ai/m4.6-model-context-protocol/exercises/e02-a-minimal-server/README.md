# E02. A minimal MCP server: discover, list and call tools

**Scenario.** Your company wants its order lookup available to every AI application through MCP. Before adopting an SDK, you write the core of a server yourself so you understand what the SDK does for you: checking each request's protocol metadata, answering `server/discover`, listing tools in pages, and calling a tool with validated arguments, returning failures the model can read.

Only the Python standard library is needed. Messages are already decoded dicts (E01 handled the text).

**Task.** In `solution.py`, write `class ToolError(Exception)` and `class ToolServer`:

- `ToolServer(name, version, page_size=2, supported_versions=("2026-07-28",))`.
- `add_tool(name, description, input_schema, fn)`: register a tool. Raise `ValueError` if the name is not 1 to 128 characters of letters, digits, `_`, `-` and `.`, or is already registered.
- `handle(msg)`: return a reply dict, or `None` for a notification (a message with no `id`). Replies are `{"jsonrpc": "2.0", "id": ..., "result": ...}` or `{"jsonrpc": "2.0", "id": ..., "error": {"code": ..., "message": ...}}`. Every result has `"resultType": "complete"`.
  1. Every request must have `params._meta` with `io.modelcontextprotocol/protocolVersion` and `io.modelcontextprotocol/clientCapabilities`. If either is missing: error `-32602`, message containing the missing key.
  2. A version not in `supported_versions`: error `-32022` with `"data": {"supported": [...], "requested": "<version>"}`.
  3. `server/discover`: result with `supportedVersions` (a list), `capabilities` `{"tools": {}}` and `_meta` `{"io.modelcontextprotocol/serverInfo": {"name": ..., "version": ...}}`.
  4. `tools/list`: tools in the order they were added, `page_size` at a time, each as `{"name", "description", "inputSchema"}`. If more remain, add `nextCursor` (a string); the client sends it back as `params.cursor`. A cursor you did not issue: error `-32602`.
  5. `tools/call` with `params.name` and `params.arguments` (default `{}`):
     - unknown tool: error `-32602` with message `"Unknown tool: <name>"`;
     - arguments that break the schema: a **result** with `isError: true` and a text block that names the problem field. Check that `arguments` is a dict, every `required` key is present, every given key with a schema `type` (`string`, `integer`, `number`, `boolean`, `array`, `object`) has that type (a `bool` is not an `integer` or a `number`), and, when `additionalProperties` is `False`, there are no other keys;
     - otherwise call `fn(**arguments)`. A string result becomes `content` `[{"type": "text", "text": ...}]`; a dict result becomes a text block with its JSON **and** `structuredContent` with the dict. `isError` is `False`;
     - `ToolError` raised by `fn`: `isError: true` with its message as the text. Any other exception: `isError: true` with the text `"Internal tool error"`.
  6. Any other method: error `-32601`.

**What if** schema problems were protocol errors instead? The client would log them and the model would never learn that `order_id` must be a string. Returning them as tool results lets the model correct itself on the next try.
