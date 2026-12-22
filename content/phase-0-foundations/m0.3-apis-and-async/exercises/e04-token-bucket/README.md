# E04. Respect the rate limit
**Scenario.** An API allows 5 requests per second with bursts up to 10. Exceeding it returns `429` and may get your key suspended.

**Task.** Implement `class TokenBucket(capacity, refill_per_sec, clock=time.monotonic)` with `try_acquire(n=1) -> bool`:
- The bucket starts full.
- Tokens refill continuously at `refill_per_sec`, never above `capacity`.
- `try_acquire` takes `n` tokens and returns `True` if enough are available, otherwise returns `False` and takes nothing.
- Use the injected `clock()` for the current time so tests can control time.

**What if** the clock jumps backwards (it can with `time.time`)? That is why you use a monotonic clock.
