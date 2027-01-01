---
id: c03
title: Retries, timeouts, backoff and rate limits
minutes: 40
---

## In plain words

When the bank's network is down, a sensible customer does not bang on the door every second. They wait a little and try again, then wait longer, and after a few tries they come back tomorrow. They refuse to stand in a queue forever, and they do not send the whole family to the counter at once. Timeouts, retries with growing waits, a little randomness and a rate limit are those same habits written in code. The one thing to remember: retry only what might work next time, and wait longer each time you try.

## Concept

Networks and remote services fail in ordinary ways: a request times out, a server restarts, a provider throttles you. A **resilient client** expects this. Four tools handle most of it: **timeouts** (never wait forever), **retries** (try again when failure is probably temporary), **backoff with jitter** (wait longer each time, with a bit of randomness) and **rate limiting** (stay under the provider's allowed request rate).

## Deep dive

**Which failures to retry.** Timeouts, connection errors, `429` and `5xx` are *transient*: the same request may work a moment later. `400`, `401`, `403`, `404`, `422` are *permanent*: retrying wastes time and may get your key blocked. Retry non-idempotent requests only with an idempotency key.

**Exponential backoff.** Wait `base * factor**attempt` seconds: 0.5s, 1s, 2s, 4s. If the server is overloaded, spacing the retries out gives it time to recover. Cap the total (attempts and maximum wait), otherwise a user waits minutes for an error message.

**Jitter.** If 1,000 clients all fail at the same moment and all retry after exactly 1 second, they stampede the server together again. Adding random jitter (for example, multiply the delay by a random number between 0.5 and 1.5) spreads them out. In the exercise you inject the sleep function; in production you add the jitter.

**Honour `Retry-After`.** If the server tells you how long to wait, use that instead of your own guess.

**Token bucket rate limiting.** A bucket holds up to `capacity` tokens and refills at a steady rate. Each request takes a token; when the bucket is empty the request must wait or be rejected. Bursts are allowed up to the capacity, but the long-run average cannot exceed the refill rate. It is simple, fast and widely used, and it is the design behind exercise E04. Use a *monotonic* clock, because wall-clock time can jump backwards.

**Timeouts at every level.** A per-request timeout, plus a total deadline for the whole operation including retries. Without the second, three retries of a 30-second timeout can take two minutes.

**Fallbacks.** When a non-essential dependency is down, degrade gracefully: show the page without recommendations, use a cached answer, or a smaller model. Exercise E03 is this idea.

**Log what happened.** Record each retry with the attempt number and reason (never the secret), so that a spike of retries is visible before it becomes an outage.

## Technical example

```python
import random, asyncio

TRANSIENT = {429, 500, 502, 503, 504}

async def call_with_retry(do_request, attempts=4, base=0.5, factor=2.0):
    for k in range(attempts):
        try:
            resp = await do_request()
            if resp.status_code not in TRANSIENT:
                return resp
            delay = float(resp.headers.get("Retry-After", base * factor**k))
        except (TimeoutError, ConnectionError):
            delay = base * factor**k
        if k == attempts - 1:
            raise RuntimeError("gave up after retries")
        await asyncio.sleep(delay * random.uniform(0.5, 1.5))
```

## Real-life scenario

A lending app calls a credit-bureau API for every loan application. On the 25th of each month, thousands of applications arrive within minutes and the bureau starts returning `429`. A client with a fixed 1-second retry hammers the bureau in lock step and is blocked for an hour. A client with a token bucket (say, 5 requests per second), backoff with jitter and `Retry-After` handling slows itself down, completes every request, and is never blocked.

*What if the bucket uses wall-clock time and the server's clock is corrected backwards by an administrator?* Elapsed time becomes negative and the bucket either refuses forever or floods. That is why the exercise's last test moves the clock backwards.

## Common mistakes

- Retrying forever.
- Retrying permanent errors.
- Identical retry timing across many clients.
- Having no overall deadline.

## Check yourself

1. Why add jitter to backoff?
2. A token bucket has capacity 10 and refills 5 per second. How many requests can pass in the first second after a long idle period? And over a minute of constant demand?
3. When should a client use a fallback instead of an error?
4. Why use a monotonic clock?
