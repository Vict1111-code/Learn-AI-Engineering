---
id: c02
title: Build it, and prove it with a replay
minutes: 50
---

## In plain words

Before a new generator goes into a hospital, the engineers do not just check that it starts. They switch off the mains on purpose, in a test, and see whether the lights stay on and for how long. The launch check does this for your service: it replays a realistic day of customers, breaks the providers on purpose, and measures what the customers would feel. You build one layer, run the replay, then build the next. The thing to remember: prove it with realistic traffic and real failures, not with a single happy request.

## Concept

The launch check works the way production testing should: it **replays realistic traffic** through the real code with controlled failures, and measures what users and the business care about (answers, cost, quality, isolation), not just whether functions return. You build the service layer by layer and run the check after each one.

The tricky parts are where two concerns meet:

- **Cache and tenancy**: a cache keyed only by question would serve Kora's refund policy to Lumen's customers. Every cache, idempotency store and rate limiter is keyed by tenant first.
- **Cache and fallback**: during an outage the small model answers complex questions less well. If those answers are cached for an hour, the outage's lower quality lasts an hour longer than the outage. Cache only answers from the model you would have chosen anyway.
- **Rate limits and idempotency**: a retried request that was already answered should get its stored answer even when the tenant is over its limit, because it costs nothing.
- **Logs and privacy**: the log line should say what happened (tenant, status, latency, model, cost, cached), not what the customer wrote. Strip email addresses before the question goes anywhere it could be stored, including the prompt and the cache key.

## Deep dive

**Routing by a rule you can explain.** The contract says the small model is as good as the large one on short, single questions. Route those to the small model first and everything else to the large one first, each with the other as fallback. This is the cascade idea from Module 6.2, with a rule instead of a confidence score. Measure it: the check compares your cost with "large for everything" on the same traffic and computes average quality from which model answered which kind of question.

**Timeouts that fit the deadline.** A user waits about 8 seconds. Give the first model at most 4, and the second whatever is left minus a margin. Pass `now + time already spent` to providers and breakers, so a slow first call is accounted for.

**One breaker per provider.** The two providers fail independently, so their breakers must too. While the large model's breaker is open, complex questions go straight to the small model; when its single probe succeeds, they go back. The check counts calls to the large model during its outage and checks that complex questions are back on it within a minute of recovery.

**Readiness that means something.** `/healthz` says the process is alive; `/readyz` says it can serve. A reasonable rule: ready unless every model breaker is open. A load balancer stops sending traffic to an instance that is not ready, which is useful when only some instances have lost their connection.

**Never let a bug become a crash.** Wrap the handler so an unexpected exception returns a 500 with a short message and the request id, and still writes the log line. The details go to the log, never to the caller.

**Test the edges you know about.** Besides the replay, write small tests for each helper: the token bucket at its limits, an idempotency key reused by another tenant, a question with an email in it, a breaker through a full open-probe-close cycle. Run them in the same workflow as the launch check.

## Technical example

How the cost check sees routing and caching, with the contract's prices, for 1,000 requests where 30% repeat and half the rest are short questions:

```python
large = (500 * 3.00 + 120 * 15.00) / 1_000_000     # dollars per call: 500 tokens in, 120 out
small = (500 * 0.15 + 120 * 0.60) / 1_000_000
n, repeats, short = 1000, 0.30, 0.5

baseline = n * large
cache_only = n * (1 - repeats) * large
routing_only = n * (short * small + (1 - short) * large)
both = n * (1 - repeats) * (short * small + (1 - short) * large)
for name, cost in [("large for everything", baseline), ("cache only", cache_only),
                   ("routing only", routing_only), ("cache and routing", both)]:
    print(f"{name:22} ${cost:5.2f} per 1,000 requests  ({cost / baseline:.0%} of baseline)")
```

It prints:

```text
large for everything   $ 3.30 per 1,000 requests  (100% of baseline)
cache only             $ 2.31 per 1,000 requests  (70% of baseline)
routing only           $ 1.72 per 1,000 requests  (52% of baseline)
cache and routing      $ 1.21 per 1,000 requests  (37% of baseline)
```

Neither change alone reaches half the baseline here; together they do, with no loss of quality, because only the short questions move to the small model.

## Real-life scenario

An e-commerce company's assistant cached answers by question text to save cost. A customer asked "where is my order?" and got another customer's tracking details, because the first customer's answer, which included their order, had been cached under the same question. The fix had three parts: cache only answers built from shared articles, never from a customer's own data; key the cache by tenant and, for personal answers, by user; and add a test that asks the same question as two users and compares the answers.

**What if** the team had added the per-user key but kept caching personal answers? Each user would have seen only their own data, but a stale cached answer would have kept showing yesterday's delivery date after the order moved. A cache needs a rule for what may be cached and for how long, not just a key.

## Check yourself

1. Why must cache keys, idempotency keys and rate limits all start with the tenant?
2. Why should a fallback model's answer not be cached for an hour?
3. In what order should the service check the idempotency store and the rate limit, and why?
4. What is the difference between `/healthz` and `/readyz`?
