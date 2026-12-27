# E03. A response cache that knows what it may reuse

**Scenario.** Many customers ask the same questions ("how long do refunds take?"). Caching answers saves money and time, but a cache can also serve a stale answer after the policy changes, or one tenant's answer to another. You build a small cache with a size limit, an expiry time and a key that includes everything the answer depends on.

Only the Python standard library is needed (`collections`, `hashlib`, `json`).

**Task.** In `solution.py`.

- `cache_key(tenant, model, prompt_version, question)`: normalise the question (lower case, strip, collapse runs of whitespace to one space, remove a trailing `?`), then return the SHA-256 hex digest of `json.dumps([tenant, model, prompt_version, normalised])`.
- A class `ResponseCache(max_items, ttl_seconds, clock)`, where `clock()` returns the current time in seconds (tests pass a fake clock):
  - `get(key)`: the stored value, or `None` if missing or older than `ttl_seconds`. An expired entry is removed. A hit makes the entry the most recently used.
  - `put(key, value)`: store it with the current time, as most recently used. If the cache then holds more than `max_items`, remove the least recently used entry.
  - `invalidate(predicate)`: remove every entry whose value makes `predicate(value)` true; return how many were removed. (Used when a policy document changes.)
  - `stats()`: `{"hits", "misses", "size"}`.

**What if** the key were the question alone? A new prompt version, another model or another tenant would all get answers written under different rules, from a cache that cannot tell the difference.
