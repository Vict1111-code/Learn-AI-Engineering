# E01. Idempotency keys: a retry must not pay twice

**Scenario.** A mobile app asks your service to create a refund. The network drops before the response arrives, so the app retries. Without care, the customer gets two refunds. The fix is an **idempotency key**: the client sends a unique key with each logical request, and the server remembers what it answered.

Only the Python standard library is needed (`hashlib`, `json`).

**Task.** In `solution.py`, write a class `IdempotentHandler(handler)` that wraps a function `handler(body) -> (status, response)`.

- `call(key, body)`:
  - If `key` is `None`, call the handler every time and return its `(status, response)`.
  - The first time a key is seen, call the handler, remember the key with a fingerprint of `body` and the result, and return the result.
  - A repeat with the same key and the same body returns the remembered result **without calling the handler**.
  - A repeat with the same key and a different body returns `(409, {"error": "key reused with a different request"})` and does not call the handler.
  - The fingerprint must not depend on dictionary key order: `{"a": 1, "b": 2}` and `{"b": 2, "a": 1}` are the same request. Use a SHA-256 of `json.dumps(body, sort_keys=True)`.
  - Results with a status of 500 or more are **not** remembered, so a retry after a server error tries again.
- `calls`: an attribute counting how many times the wrapped handler actually ran.
- `scope(tenant, key)`: a static method that returns the storage key `f"{tenant}:{key}"`. Use it inside `call_for(tenant, key, body)`, which behaves like `call` but keeps each tenant's keys separate.

**What if** you remembered failed results too? A request that hit a database timeout would fail forever: every retry gets the stored 500 back.
