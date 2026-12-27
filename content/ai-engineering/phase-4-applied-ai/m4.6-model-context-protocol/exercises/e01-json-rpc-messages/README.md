# E01. JSON-RPC messages: parse, classify and answer one line

**Scenario.** Before you trust any MCP SDK, you write the bottom layer yourself: the code that reads one line from a stdio server's input, works out what kind of message it is, calls the right handler and writes back exactly one line, or nothing. Every MCP server and client has this layer, and most "my server does nothing" bugs live here.

Only the Python standard library is needed.

**Task.** In `solution.py`:

- `classify(msg)`: `msg` is a decoded JSON value. Return `"request"` (a dict with `"jsonrpc": "2.0"`, a string `method` and an `id` that is a string or an integer, not `None` and not a `bool`), `"notification"` (`"jsonrpc": "2.0"`, a string `method`, no `id` key), `"response"` (`"jsonrpc": "2.0"`, an `id` key, and exactly one of `result` or `error`, with no `method`), or `"invalid"` for anything else.
- `class InvalidParams(Exception)`: handlers raise it when their parameters are wrong.
- `handle_line(line, methods)`: `line` is one line of text; `methods` maps a method name to a function that takes the `params` dict (use `{}` when there are none) and returns a result dict. Return the reply as **one line of JSON** (a string with no newline), or `None` when no reply must be sent:
  - Text that is not JSON: error `-32700` with `"id": null`.
  - A `"notification"`: call its handler if there is one (ignore any exception) and return `None`. Never reply to a notification.
  - A `"response"`: return `None` (a server does not answer answers).
  - Anything else that is not a request: error `-32600`, with the message's `id` if it is a dict with a string or integer `id`, otherwise `null`.
  - A request for a method not in `methods`: error `-32601`.
  - A handler that raises `InvalidParams`: error `-32602` with the exception's text as the message.
  - A handler that raises anything else: error `-32603` with the message `"Internal error"` (do not leak the exception text).
  - Otherwise: `{"jsonrpc": "2.0", "id": <same id>, "result": <handler's result>}`.

An error reply is `{"jsonrpc": "2.0", "id": ..., "error": {"code": ..., "message": ...}}`. Messages for `-32700`, `-32600` and `-32601` are `"Parse error"`, `"Invalid request"` and `"Method not found"`.

**What if** your server answered notifications with an error "method not found"? A strict client would read a response with no request waiting and drop the connection. Silence is the correct answer to a notification.
