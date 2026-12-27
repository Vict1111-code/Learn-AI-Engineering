# E01. Call a model with retries

**Scenario.** Your app calls a model API a few thousand times a day. Some calls fail: the provider is busy (429), a server has a bad moment (500, 503), or the connection drops. Others fail because your request is wrong (400, 401, 404, 422), and trying again only wastes time and money. You write the retry logic that real SDKs use, so that you understand it and can set it sensibly.

Only the Python standard library is needed. The tests give you a fake `call` that fails in planned ways, a fake `sleep` that records the waits instead of waiting, and a fake `rand` so the jitter is predictable.

**Task.**

- `APIError(status, retry_after=None)` is given. `status` is `None` for a broken connection.
- `should_retry(error)`: true for connection errors (`status is None`) and for 408, 409, 429 and every status of 500 or more. False for everything else.
- `backoff_delay(attempt, base=0.5, cap=8.0, rand=random.random)`: for retry number `attempt` (0 for the first retry): `d = min(cap, base · 2^attempt)`, then return `d · (0.5 + 0.5 · rand())`. This keeps at least half the wait, and spreads the rest so that many clients do not retry at the same moment.
- `call_with_retries(call, max_retries=2, base=0.5, cap=8.0, max_wait=30.0, sleep=time.sleep, rand=random.random)`:
  - Call `call()` and return its result.
  - On an `APIError` that should be retried, wait and try again, up to `max_retries` retries. Use the server's `retry_after` if it gives one and it is longer than your backoff.
  - If a wait would bring the total waiting above `max_wait`, stop and raise the error instead. A user is waiting; a short honest failure is better than a long silence.
  - Raise errors that should not be retried immediately, and raise the last error when the retries are used up.
  - Return the result only. The test counts the calls and reads the waits from `sleep`.

**What if** you retried a 400 error? The request is wrong; it fails the same way three times, and your user waits for three failures instead of one. Worse, a retried 401 can hide an expired key for hours behind "temporary errors" in your logs.
