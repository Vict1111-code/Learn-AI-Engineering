# E05. Check the request before anything else

**Scenario.** Kora's message endpoint is the busiest door of the service, and every bad request that slips through it costs something: a model call on an empty message, a 2 MB paste sent to a paid API, a crash whose error text shows a database address to a stranger. The rule of the team is simple: **every bad request gets a clear 4xx, nothing crashes with a 500, and no error ever shows what is inside the server.** You write the gate that runs before any model call.

Only the Python standard library is needed (`re`).

**Task.** In `solution.py`, write two functions.

1. `validate_message(request, keys, conversations, max_chars=4000)` returns `(status, body)`.
   - `request` is a dict `{"method", "path", "headers", "json"}`, but treat it as untrusted: any of these may be missing, `None` or of the wrong type. If `request` is not a dict at all, return `(400, {"error": "bad request"})`.
   - `keys` is `{api_key: {"tenant", "user", "role"}}`; `conversations` is `{conversation_id: {"tenant", "user"}}`.
   - Check in this order, and return at the first failure:
     1. The path must match `/conversations/{id}/messages` (the pattern `ROUTE` in the starter): else `(404, {"error": "not found"})`.
     2. The method must be `"POST"`: else `(405, {"error": "method not allowed"})`.
     3. A header named `Authorization` (in any letter case) must be `"Bearer <key>"` with a known key: else `(401, {"error": "unauthorized"})`.
     4. The conversation must exist **and** belong to the caller's tenant and user: else `(404, {"error": "not found"})`, the very same answer as an unknown route.
     5. `json` must be a dict whose `"content"` is a string: else `(422, {"error": "invalid body"})`.
     6. The content, with spaces and newlines stripped from both ends, must not be empty: else `(422, {"error": "empty message"})`.
     7. The stripped content may have at most `max_chars` characters: else `(413, {"error": "message too long"})`.
   - On success return `(200, {"tenant", "user", "conversation", "content"})` with the stripped content. The tenant and user come from the key, never from the body.
2. `safe(handler)` returns a new function `wrapped(request)`. It returns `handler(request)`; if the handler raises `KeyError`, `TypeError` or `ValueError` (usually a client's bad input), it returns `(400, {"error": "bad request"})`; if it raises anything else, `(500, {"error": "internal error"})`. The exception's own text never appears in the answer.

**Why this is a piece of the project.** The project's `api_check.py` sends exactly these requests: no key, another tenant's conversation, an empty message, 4,001 characters, the wrong method. Put this gate at the top of the message endpoint and most of those checks pass at once.

**What if** the check for "this conversation is yours" came before the check for the key? Then a caller with no key could learn which conversation ids exist, one `404` or `403` at a time. The order of the checks is part of the security.

**What if** the gate counted the length before stripping? A message of 3,990 letters and 20 spaces would be refused, and the user would never understand why. Clean first, then measure what you will actually send.

*Adapted from the 01 Edu subject [lets-play](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/15-Java/lets-play), rewritten for this course.*
