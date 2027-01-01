# E07. A client that builds requests and matches the replies

**Scenario.** E01 and E02 were the server side. Now you are the host, and you write the client half that your support agent uses to talk to a server: it builds every request with a fresh id and the metadata of the current protocol version, remembers which requests are waiting, matches each reply to its request (replies can arrive in any order over Streamable HTTP), ignores replies it did not ask for, tells tool failures from protocol errors, and when a server says it does not speak the client's version, picks one that both sides speak and sends the request again.

Only the Python standard library is needed. Messages are dicts; turning them into lines of text was E01's job.

**Task.** Write `class Client`:

- `Client(versions=("2026-07-28", "2025-11-25"), name="support-host")`: `versions` is the client's list of versions, most preferred first. The client starts with the first one. Ids start at 1.
- `request(method, params=None)`: return a request dict `{"jsonrpc": "2.0", "id": N, "method": method, "params": {...}}` with the next id. `params` is a copy of the given params plus `"_meta"`: `{"io.modelcontextprotocol/protocolVersion": <current version>, "io.modelcontextprotocol/clientCapabilities": {}, "io.modelcontextprotocol/clientInfo": {"name": name, "version": "1.0"}}`. Remember the request as **pending** (its method and the params you were given).
- `notify(method, params=None)`: return `{"jsonrpc": "2.0", "method": method, "params": <copy of params or {}>}`, with no id and no `_meta`, and nothing pending.
- `pending()`: a sorted list of the ids still waiting.
- `receive(msg)`: handle one reply and return a pair:
  - no `id`, an id that is not pending (unknown, or already answered) or no `result` and no `error`: `("unexpected", None)`, and nothing changes;
  - otherwise the id stops being pending, and:
  - an `error` with code `-32022`: look at `error["data"]["supported"]`. If one of the client's `versions` is in it, switch to the **first such version in the client's order**, and return `("retry", <a new request for the same method and params>)`. If none is, `("error", (-32022, message))`;
  - any other `error`: `("error", (code, message))`;
  - a `result` with `isError` true: `("tool_error", text)` where `text` joins the `text` of every block of type `"text"` in `content` with `" "`;
  - any other `result`: `("ok", result)`.
- `version`: an attribute with the current version.

**Why this is a piece of the project.** The project's agent uses your help-centre server. If you use the SDK, this is what it does for you; if you use your own E01 and E02 code, this is the missing half. Either way, the two rules your tests should prove are the ones here: every reply goes to the request that asked for it, and a tool failure reaches the model as a result, not as a crash.

**What if** you matched replies by order ("the next reply is for the oldest request")? With one request at a time, it works. With two in flight, a slow `search_articles` and a fast `get_order`, the agent would get the article list as the order details. Ids exist for exactly this.

**What if** a server answered the same id twice, by a bug or a replay? The second reply is `"unexpected"` and ignored. Accepting it could make the agent act twice on one request.
