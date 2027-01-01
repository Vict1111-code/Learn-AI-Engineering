---
id: c02
title: Failing gracefully when dependencies fail
minutes: 50
---

## In plain words

When the power goes off in a Lagos shop, a good shop owner does not close the shop and wait. A generator starts, the lights stay on, and only the air conditioner waits until the grid power is back. The owner also does not keep flicking the main switch every second to check, because that could damage the wiring. A reliable service does the same when a supplier fails: it stops waiting, switches to plan B, and checks now and then whether the supplier is back. The thing to remember: decide in advance what you do when each thing you depend on breaks.

## Concept

An AI service depends on things it does not control: the model provider, the vector database, a search API, the payments service. Each will fail sometimes, by erroring, by slowing down, or by refusing extra traffic. A reliable service is one that keeps doing something useful when they do. Four tools cover most of it:

- **Timeouts** on every call, so a slow dependency cannot hold a request (and its thread, memory and connection) forever. Module 6.1 introduced them with retries and backoff.
- **Circuit breakers**, so that after repeated failures the service stops calling a sick dependency for a while and goes straight to plan B. Martin Fowler's description has three states: closed (calls go through and failures are counted), open (calls fail at once), and half-open (after a cool-down, a trial call decides whether to close again).
- **Fallbacks**: a second model from another provider, a smaller self-hosted model (Module 6.3), a cached answer for common questions, or an honest degraded mode ("I can't look up your order right now; here is how to check it yourself").
- **Bulkheads**: separate pools of connections or workers for each dependency, so one slow dependency cannot use up the capacity the others need.

## Deep dive

**Timeouts from the deadline.** Start with how long a user will wait (the deadline), then divide it among the steps. If the user waits 8 seconds and the fallback needs about 3, the primary can have at most about 4. Pass the remaining time along: each step's timeout is the smaller of its own limit and what is left. A timeout longer than the deadline protects nothing.

**Set timeouts from data.** Look at the latency distribution of each dependency when it is healthy. A timeout just above its p99 cuts off almost no good calls and stops waiting quickly when it is sick. For streaming model calls, use two: time to first token, and time between tokens.

**Retries need a budget.** Retrying a failed call is good for rare, random errors and terrible during an outage or overload: three retries turn one call into four, multiplying the load on a dependency that is already struggling (a **retry storm**). Retry at most once, with backoff and jitter, only for errors that can succeed on a second try, and cap retries for the whole service (for example, retries may add at most 10% to traffic). When you are being rate limited, do not retry the same provider at all within the deadline.

**Circuit breaker settings.** Open after a share of recent calls fails (5 of the last 10, or 50% over 20 seconds with a minimum number of calls), so one error does not trip it. Count timeouts as failures. Stay open for a cool-down of seconds, not minutes, so recovery is noticed quickly. In half-open, send one probe, or a small share of traffic, never everything. Keep one breaker per dependency (and per region or model, if they fail separately), and expose its state on a dashboard.

**Choosing fallbacks for AI.** Rank them by quality and check each one is really independent: a "fallback" model from the same provider and region often fails together with the primary. Decide per feature what degraded behaviour is acceptable: a support assistant can fall back to a smaller model; a feature that gives medical or financial answers may be better turned off with an honest message than answered by a weaker model. Track how much traffic each fallback serves, because a fallback that quietly serves 30% of traffic is hiding an incident.

**Test the failure paths.** Fallbacks that never run do not work when needed. Inject failures on purpose, in staging and carefully in production (**chaos engineering**, **game days**): block the primary for ten minutes and watch the breaker open, the fallback take over and the alerts fire.

## Technical example

Count what three policies do to a provider that is down for 600 seconds at 2 requests a second:

```python
requests = 600 * 2

naive_retry = requests * 4                       # 1 call + 3 retries each
no_breaker = requests * 1                        # 1 call each, then fallback
breaker = 5 + 600 // 10                          # 5 failures to open, then one probe every 10 s

for name, calls in [("retry 3 times", naive_retry), ("fallback, no breaker", no_breaker),
                    ("breaker + fallback", breaker)]:
    print(f"{name:22} {calls:5d} calls to the sick provider ({calls / 600:.1f} per second)")
```

It prints:

```text
retry 3 times           4800 calls to the sick provider (8.0 per second)
fallback, no breaker    1200 calls to the sick provider (2.0 per second)
breaker + fallback        65 calls to the sick provider (0.1 per second)
```

The breaker cuts the load on the sick provider by more than 90%, which helps it recover, and every request after the first few skips the wait and goes straight to the fallback.

## Real-life scenario

When a large model provider had a two-hour partial outage, a company whose support bot called it with a 60-second timeout and three retries saw every request hang for up to four minutes. Their web servers ran out of workers, so even pages without the bot went down. A competitor with a 5-second timeout, a circuit breaker and a fallback to another provider's model saw a small rise in latency and a slightly different tone of answers for two hours; most customers never noticed.

**What if** the first company had only lowered the timeout, without a breaker or fallback? Requests would have failed in 5 seconds instead of 4 minutes, and the rest of the site would have stayed up, which is much better. But every support request would still have failed for two hours. Timeouts protect the service; fallbacks protect the user.

## Common mistakes

- No timeout, or a timeout longer than the user's patience.
- Retrying several times during an outage or a rate limit.
- A breaker that opens on one error, or never probes, or probes with all traffic.
- A fallback that shares the primary's provider, region or quota.
- Fallback paths that were never tested and fail when needed.

## Check yourself

1. How do you choose a timeout for a dependency, given a user deadline of 8 seconds?
2. Describe the three states of a circuit breaker and what moves it between them.
3. Why do retries make an outage worse, and what limits them?
4. Give one AI feature where an honest error is better than a fallback model.
