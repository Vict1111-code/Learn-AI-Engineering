# E01. Retry without hammering the server
**Scenario.** A weather API sometimes answers `503`. A good client retries a few times with growing waits, otherwise a brief outage on the server becomes a stampede of retries from every client at once.

**Task.** Implement `async def retry(fn, *, attempts=3, base_delay=0.5, factor=2.0, retry_on=(Exception,), sleep=asyncio.sleep)`:
- Call `await fn()`. On success return its value.
- On an exception in `retry_on`, wait `base_delay * factor**k` seconds (k = 0 for the first wait) using the injected `sleep`, then try again.
- After `attempts` total tries, re-raise the last error.
- Exceptions not in `retry_on` propagate immediately with no waiting.

The `sleep` argument exists so tests do not really wait.

**What if** you retried on every exception, including a bug in your own code? You would hide the bug behind three slow failures.
