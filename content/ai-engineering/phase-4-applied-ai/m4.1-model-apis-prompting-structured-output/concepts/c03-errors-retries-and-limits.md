---
id: c03
title: "Errors, retries, timeouts and rate limits"
minutes: 45
---

## In plain words

Calling a model is like phoning a busy office. Sometimes the line is engaged, so you wait a moment and try again, waiting a little longer each time. But if the office says "wrong number", calling again a hundred times will not help. If everyone in town calls back at exactly the same second, the line stays jammed, so each caller waits a slightly different time. And the office only takes so many calls an hour, so a good caller spreads the calls out. **Remember: retry only what might work next time, wait a little longer each time, and stop in time.**

## Concept

A model API is a service on the other side of the internet. It is sometimes busy, sometimes slow, and sometimes down for a few seconds. Your code will see errors in normal operation, not only on bad days. Reliable code sorts errors into two kinds: those worth trying again (the service is busy or had a hiccup), and those that will fail every time (your request is wrong). It retries the first kind with growing pauses, gives up in time, and reports the second kind at once.

## Deep dive

**Which errors to retry.**

| Status | Meaning | Retry? |
|---|---|---|
| connection error, 408 | network trouble, timeout | yes |
| 409 | conflict, often temporary | yes |
| 429 | too many requests or tokens per minute | yes, after a pause |
| 500 and above | the provider's problem | yes |
| 400, 422 | your request is malformed | no, fix it |
| 401, 403 | key missing, wrong or not allowed | no, alert someone |
| 404 | wrong model name or address | no |

**Backoff with jitter.** Wait a little after the first failure, longer after the second: 0.5, 1, 2, 4 seconds, up to a cap. If many clients fail at the same moment and all wait exactly the same, they all come back at the same moment and overload the service again. Adding a random part to each wait (**jitter**) spreads them out. When the server sends a `Retry-After` value, wait at least that long.

**The SDKs already do some of this.** OpenAI's official SDKs retry certain errors automatically, by default twice, with exponential backoff. Know what your SDK does, and set it deliberately: if you add your own retries on top of the SDK's, two retries times three retries quietly become nine calls.

**Timeouts and a waiting budget.** A request that hangs is worse than one that fails. Set a timeout on every call, and a limit on the total time spent retrying. If a user is waiting for a chat reply, 30 seconds of silence and then an error is worse than a quick "please try again".

**Rate limits are a budget, not an accident.** Providers limit requests and tokens per minute. Many 429 errors mean you are sending more than your limit allows. Retrying helps with bursts; for a steady overload you need to slow down, queue work, or ask for a higher limit.

**Retries and side effects.** Retrying a pure question is safe. Retrying a call whose result your code then acts on (sends an email, charges a card) can repeat the action. Module 4.4 returns to this as idempotency: an operation that has the same effect whether it runs once or twice.

## Technical example

The wait schedule of E01 for three clients after the same failure:

```python
import random

random.seed(7)
for attempt in range(5):
    d = min(8.0, 0.5 * 2 ** attempt)
    waits = [round(d * (0.5 + 0.5 * random.random()), 2) for _ in range(3)]
    print(f"retry {attempt + 1}: up to {d:4.1f} s, three clients wait {waits}")
```

It prints:

```text
retry 1: up to  0.5 s, three clients wait [0.33, 0.29, 0.41]
retry 2: up to  1.0 s, three clients wait [0.54, 0.77, 0.68]
retry 3: up to  2.0 s, three clients wait [1.06, 1.51, 1.04]
retry 4: up to  4.0 s, three clients wait [2.87, 2.14, 2.18]
retry 5: up to  8.0 s, three clients wait [5.7, 7.31, 4.5]
```

Without jitter, all three would come back at exactly 0.5, 1, 2, 4 and 8 seconds, together.

## Real-life scenario

A school's essay-feedback tool sends 600 essays to a model at 8 a.m., when the teacher presses one button. Half the requests get 429 errors, the tool retries them all immediately, and more fail. What if the requests had gone through a small queue with a limit on how many run at once, and retries with jittered backoff? The batch takes a few minutes longer to start, but finishes without a single failed essay, and the provider's rate limit is respected instead of hammered.

## Common mistakes

- Retrying every error, including 400 and 401.
- Retrying with no pause, or with the same pause for every client.
- No timeout, so a hung request blocks a user for minutes.
- Retries in your code on top of the SDK's retries, multiplying the calls.
- Retrying calls whose results trigger actions, without making those actions safe to repeat.

## Check yourself

1. Which of these should be retried: 401, 429, 503, 422?
2. Why is jitter added to the backoff?
3. What if the server says `Retry-After: 20` and your budget is 15 seconds?
4. How many calls can one request cause if the SDK retries twice and your code retries twice?
