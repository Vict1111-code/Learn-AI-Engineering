# E07. Stay under the rate limit instead of hitting it

**Scenario.** A school in Kumasi uses a model to give feedback on essays. At 8 a.m. a teacher presses one button and 600 essays go out at once. The provider allows 60 requests and 20,000 tokens per minute on this account, so half the calls come back with 429, and the retries of E01 make the crowd worse (lesson 3: *rate limits are a budget, not an accident*). You write a limiter on your side that spends the budget evenly, so the provider never has to say no.

Only the Python standard library is needed. The tests give you a fake `clock` (a function that returns the time in seconds) and a fake `sleep` that moves that clock forward, so nothing really waits.

**Task.** Write `class RateLimiter(requests_per_minute, tokens_per_minute, clock)`. It keeps two *token buckets*, one counting requests and one counting tokens:

- Each bucket starts **full** (it holds its whole per-minute limit) and refills continuously at `limit / 60` per second, never above the limit. Use `clock()` to see how much time has passed.
- `wait_time(tokens)` returns how many seconds to wait until **both** buckets hold enough: at least 1 request and at least `tokens` tokens. Return `0.0` when the call may go now. If `tokens` is more than `tokens_per_minute`, or less than 1, raise `ValueError`: that call can never fit, and waiting forever is a bug.
- `try_acquire(tokens)` returns `True` and takes 1 request and `tokens` tokens from the buckets when `wait_time(tokens)` is `0.0`; otherwise it returns `False` and takes nothing.
- `run(call, tokens, sleep)` waits with `sleep(wait_time(tokens))` as long as it is not allowed yet, then takes from the buckets and returns `call()`. It never calls `sleep(0)`.

For `tokens`, the caller passes the estimated prompt tokens **plus** the output limit (`max_tokens`). Providers count the output limit against your budget before the answer exists, so this is the honest number.

**Why this is a piece of the project.** Part B of the project is about reliability. Retries (E01) handle a busy provider; this limiter stops *you* from being the reason it is busy. Put it in front of the retry loop for batch jobs.

**What if** you only limited requests per minute? Sixty short questions would pass, but sixty essays of 800 tokens each are 48,000 tokens, more than twice the budget. Most real 429s on big batch jobs come from the token limit, not the request limit.
