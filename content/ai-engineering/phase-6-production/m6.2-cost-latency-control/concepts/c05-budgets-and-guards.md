---
id: c05
title: Budgets, limits and cost in CI
minutes: 40
---

## In plain words

Think of a prepaid electricity meter. A household can only use what it has loaded, and the meter beeps when credit runs low, so one broken heater cannot run up a bill for months. A tap that lets water out only so fast fills a glass quickly but stops a burst pipe from emptying the tank overnight. Nobody waits for the first big bill to fit these things. The one thing to remember: put the limits in place before the surprise, not after it.

## Concept

Optimising the average request is half the job. The other half is making sure nothing unusual can produce a huge bill: a customer's script stuck in a loop, an agent that keeps calling tools, a prompt change that doubles reply length, someone deliberately flooding your free tier. Unbounded consumption is on the OWASP Top 10 for LLM applications (Module 5.5) for good reason.

Guards come in layers:

- **Per-request limits**: maximum input size, `max_tokens` on every call, a step cap on agents.
- **Rate limits**: requests or tokens per minute, per user and per tenant.
- **Budgets**: dollars per day or month, per tenant, with a warning before the stop.
- **Alerts**: spend that is far above its usual level for the hour, per tenant and per route.
- **Checks in CI**: a change that makes the typical request much more expensive fails the build, like a quality regression (Module 5's eval gate).

## Deep dive

**Rate limits with a token bucket.** A bucket holds up to `capacity` tokens and refills at a steady `rate`. Each request takes one (or takes its estimated token count, for token-based limits). Bursts up to the capacity are allowed; the long-run rate cannot exceed the refill rate. Return `429 Too Many Requests` with a `Retry-After` header when the bucket is empty, so well-behaved clients back off (lesson 1 of Module 6.1). Exercise 4 builds one.

**Budgets that degrade gracefully.** A hard stop at 100% of budget is a blunt instrument: the customer's users suddenly get errors. Better: warn the account owner at 80%; at 100%, switch that tenant to a cheaper configuration (small model, shorter replies) or a queue, and only block when a hard ceiling is reached. Make the behaviour part of the customer's plan, so it is expected. Check the budget *before* the call with an estimate (input tokens are known; output is capped), and record the real cost after.

**Agents need a step cap and a cost cap.** An agent loop should stop after N steps or after spending X dollars in one task, whichever comes first, and return what it has with an honest message. Module 5.5's red-team scenarios included a loop; this is the defence on the cost side.

**Cost regression tests.** Keep a fixed set of representative requests. In CI, run them (or replay recorded token counts through your pricing code) and compare average input tokens, output tokens and cost per request with the main branch. Fail the build if cost per request rises more than, say, 15% without an explicit approval. Prompt changes are the usual culprit: an extra paragraph of instructions is paid for on every request forever.

**Unit economics per tenant.** Compare each tenant's model cost with what they pay. A customer on a flat-price plan whose users chat all day may cost more than they bring in. The ledger from lesson 1 makes this visible; pricing decisions are then a business conversation with numbers, not a surprise at the end of the quarter.

**Watch the guards themselves.** Count warnings, degradations, blocks and 429s per tenant. A guard that fires every day for one customer means a plan that does not fit their use, or a bug in their integration; either way someone should talk to them.

## Technical example

A night of traffic from one tenant, with a runaway client starting at 02:00, under a daily budget with a warning and a degraded mode:

```python
budget, spent = 50.0, 0.0
COST = {"normal": 0.004, "degraded": 0.0008}                  # dollars per request
hourly_requests = [300, 280, 9000, 9000, 9000, 400]          # 00:00 to 05:00; a loop starts at 02:00
warned = blocked = False
mode = "normal"

for hour, n in enumerate(hourly_requests):
    served = 0
    for _ in range(n):
        if spent + COST[mode] > budget * 1.2:                 # hard ceiling: stop serving this tenant
            blocked = True
            break
        spent += COST[mode]
        served += 1
        if not warned and spent >= 0.8 * budget:
            warned = True
            print(f"  {hour:02d}:00 warning sent to the account owner")
        if mode == "normal" and spent >= budget:
            mode = "degraded"
            print(f"  {hour:02d}:00 switched to the small model")
    note = "  blocked" if blocked else ""
    print(f"{hour:02d}:00  requests {n:5}  served {served:5}  spent ${spent:6.2f}  {mode}{note}")
```

It prints:

```text
00:00  requests   300  served   300  spent $  1.20  normal
01:00  requests   280  served   280  spent $  2.32  normal
02:00  requests  9000  served  9000  spent $ 38.32  normal
  03:00 warning sent to the account owner
  03:00 switched to the small model
03:00  requests  9000  served  9000  spent $ 54.87  degraded
04:00  requests  9000  served  6416  spent $ 60.00  degraded  blocked
05:00  requests   400  served     0  spent $ 60.00  degraded  blocked
```

The owner hears about it at 03:00, the tenant's users keep getting (cheaper) answers for another hour, and the night stops at $60. Without the guards it would have cost 0.4 cents for each of nearly 28,000 requests, about $112, and the loop would have run until someone woke up.

## Real-life scenario

A startup offered a free tier of its writing assistant with a limit of 50 requests per user per day. Someone wrote a script that created thousands of free accounts and used them as a free model API, and the bill for one weekend was more than the company's monthly revenue. The per-user limit had worked perfectly; there was no limit on how many users signed up, and no global budget alert. Afterwards they added a per-IP and per-device signup limit, a global daily spend alert at three times the usual level, and a cap on free-tier spend per day that put new free requests in a queue once reached.

**What if** the spend alert had existed from the start? It would have fired on Saturday morning, a few hours into the abuse, instead of the founders finding out from the invoice.

## Common mistakes

- No `max_tokens`, no agent step cap, no input size limit.
- Limits per user but none per tenant or overall.
- A budget that only blocks, with no warning or degraded mode.
- Prompt changes merged without checking what they do to cost per request.
- Never comparing what a tenant costs with what they pay.

## Check yourself

1. What does a token bucket allow that a fixed "N requests per minute" counter does not?
2. Describe a graceful sequence of steps as a tenant approaches its daily budget.
3. What would a cost regression check in CI compare, and when should it fail?
4. Which guard would have stopped the free-tier abuse in the scenario earliest?
