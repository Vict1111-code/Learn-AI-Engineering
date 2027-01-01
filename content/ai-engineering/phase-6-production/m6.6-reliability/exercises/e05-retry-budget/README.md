# E05. Retries that cannot become a storm

**Scenario.** When the model provider has a bad minute, every one of Kora Assist's requests fails, and every one is retried three times. The provider, which was already struggling, now gets four times the usual traffic, exactly when it can least take it, and the bad minute becomes a bad hour. Two habits stop this. **Exponential backoff with jitter**: wait longer after each failure, by a random amount, so thousands of clients do not all retry at the same instant. And a **retry budget**: retries may add at most about 10% to the normal traffic, however bad things get (the SRE book's chapter on cascading failures and the Amazon Builders' Library both recommend such a limit). Time and randomness are passed in, so tests never sleep.

Only the Python standard library is needed (`random` is passed in).

**Task.** In `solution.py`.

- `backoff(attempt, base=0.1, cap=5.0)`: the longest wait before retry number `attempt` (0 for the first retry): `min(cap, base * 2 ** attempt)`.
- `jittered(attempt, rng, base=0.1, cap=5.0)`: "full jitter": a random wait between 0 and `backoff(attempt, base, cap)`, as `rng.uniform(0, backoff(...))`, rounded to 4 places.
- `RetryBudget(ratio=0.1, max_tokens=10.0, start=10.0)`: a token bucket for retries.
  - `on_request()`: call it once for every new request; it adds `ratio` tokens, never above `max_tokens`.
  - `try_spend()`: if at least 1 token is left, take one and return `True`; otherwise return `False`.
  - `tokens`: the tokens left, as a float.
- `call(fn, budget, sleep, rng, max_attempts=3, retryable=("timeout", "overloaded"))`: one request. Call `budget.on_request()` once, then `fn()`, which returns a status string. Return `(status, attempts)` as soon as the status is `"ok"` or not in `retryable` (a bad request will fail the same way again). After a retryable failure, if `attempts < max_attempts` and `budget.try_spend()`, call `sleep(jittered(attempts - 1, rng))` and try again; otherwise return the last status.

**Why this is a piece of the project.** The project's checker allows at most 1.3 calls per request and under 1% rate-limited primary calls. Retrying the same sick provider spends both. The budget and the backoff keep your retries from making an incident worse.

**What if** every client waits exactly 0.1, 0.2 and 0.4 seconds? Then all the clients that failed together retry together, in waves, and each wave hits the recovering provider at the same moment. Jitter spreads them out so the provider sees a steady trickle.

**What if** the budget is empty? The request fails at once instead of waiting. That sounds worse, but the user was going to get an error anyway, and now the provider gets a chance to recover. The fallback (exercise 8) is where the remaining deadline is better spent.
