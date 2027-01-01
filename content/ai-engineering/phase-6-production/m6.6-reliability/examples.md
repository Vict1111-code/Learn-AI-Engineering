# Worked examples: Reliability

## Example 1. Writing SLOs for Kora Assist

| SLI | Measured at | SLO (30 days) | Budget |
|---|---|---|---|
| Requests answered within 8 s | API gateway | 99.5% | about 3.6 hours of full outage |
| Answers within 3 s | API gateway | 95% | 5% of requests may be slower |
| Answers passing validation and grounding checks | 5% sample of live traffic | 98% | 2% of sampled answers |

**Scenario.** *"Can we promise 99.99%?"* The model provider's own SLA is 99.9%. Without a fallback from another provider, one ordinary provider incident would break the promise. With a fallback, 99.5% is comfortable and leaves budget for releases.

## Example 2. A timeout budget for one request

```python
deadline = 8.0
steps = [("retrieval", 0.5), ("primary model", 4.0), ("fallback model", 3.0)]
left = deadline
for name, limit in steps:
    timeout = min(limit, left - 0.1)
    print(f"{name:15} timeout {timeout:.1f} s")
    left -= timeout
print(f"worst case total: {deadline - left:.1f} s of {deadline} s")
```

It prints:

```text
retrieval       timeout 0.5 s
primary model   timeout 4.0 s
fallback model  timeout 3.0 s
worst case total: 7.5 s of 8.0 s
```

Even if every step uses its full timeout, the user gets an answer or an honest error within the deadline.

## Example 3. Which alerts page

| Situation | Simple rule (errors over 1% in 5 min) | Burn-rate rules |
|---|---|---|
| One bad minute, 30% errors | pages | quiet |
| Full outage | pages in a minute | pages in about 5 minutes |
| 4% errors for 5 hours | pages at once | pages after about 4.5 hours |
| 2% errors for a day | pages all day | ticket, no page |

**Scenario.** *"Five minutes is too slow for the outage page."* For a 99.5% SLO, 5 minutes of full outage uses about 2% of the month's budget. Paging faster means paging for blips too. If faster detection matters more, a separate fast alert on the provider's health (not the SLO) can start the fallback automatically without waking anyone.

## Example 4. A blameless rewrite

| Blaming | Blameless |
|---|---|
| "Ada set the timeout to 60 s." | "The client library's default timeout was 60 s and nothing required an explicit one." |
| "On-call missed the alert." | "The alert paged 40 times that week, most of them not needing action, so pages were muted at night." |
| "Nobody tested the fallback." | "The fallback path had no automated test and had not run in production for four months." |

Each blameless version points to a fix that protects the next person.

## Example 5. Four attempts, or a budget

The provider is down for a minute and 1,000 requests arrive. Each request may try up to four times. How many calls does the provider get, with and without a retry budget of 10% (exercise 5)?

```python
def provider_calls(requests, down, max_attempts=4, budget_ratio=None):
    """How many calls the provider gets for `requests` requests."""
    calls, tokens = 0, 10.0
    for _ in range(requests):
        if budget_ratio is not None:
            tokens = min(10.0, tokens + budget_ratio)
        for attempt in range(1, max_attempts + 1):
            calls += 1
            if not down or attempt == max_attempts:
                break                                  # it worked, or we give up
            if budget_ratio is not None:
                if tokens < 1:
                    break                              # no retry budget left: fail fast
                tokens -= 1
    return calls


for down in (False, True):
    plain = provider_calls(1000, down)
    budget = provider_calls(1000, down, budget_ratio=0.1)
    state = "down" if down else "fine"
    print(f"provider {state}: {plain} calls without a budget, {budget} with a 10% budget")
```

It prints:

```text
provider fine: 1000 calls without a budget, 1000 with a 10% budget
provider down: 4000 calls without a budget, 1109 with a 10% budget
```

**Scenario.** *"Retries make us more reliable."* When the provider is fine, they cost nothing. When it is down, plain retries multiply its load by four at the worst moment; with the budget, retries add about 10% and then stop. The 10 tokens in the bucket at the start are why it is 1,109 and not 1,100.

*What if* only a few requests fail, say 1%? Then the budget never runs out, and every failed request still gets its retries. The budget only bites when failures are widespread, which is exactly when retrying does not help.

## Example 6. An outage the prober did not see

A probe log (exercise 6) from a server restart. The service went down, and so did the prober, which ran on the same machine.

```python
from datetime import datetime

log = """2027-01-05 14:00:00 - UP
2027-01-05 14:00:05 - DOWN
2027-01-05 14:00:10 - DOWN
2027-01-05 14:21:30 - DOWN
2027-01-05 14:21:35 - UP
2027-01-05 14:21:40 - UP""".splitlines()

probes = [(datetime.strptime(line[:19], "%Y-%m-%d %H:%M:%S"), line[22:]) for line in log]
down_from = next(t for t, s in probes if s == "DOWN")
up_again = next(t for t, s in probes if s == "UP" and t > down_from)
silent = [(a, b) for (a, _), (b, _) in zip(probes, probes[1:]) if (b - a).seconds > 15]
print("outage:", down_from.time(), "to", up_again.time(), "=", (up_again - down_from).seconds // 60, "min")
for a, b in silent:
    print("no probes from", a.time(), "to", b.time(), "=", (b - a).seconds // 60, "min we cannot see")
```

It prints:

```text
outage: 14:00:05 to 14:21:35 = 21 min
no probes from 14:00:10 to 14:21:30 = 21 min we cannot see
```

**Scenario.** *"We were down for 21 minutes."* Maybe. For all but the first few seconds, nobody was measuring. The service may have been back at 14:05, or down until 14:21. The postmortem should say "between a few seconds and 21 minutes; the prober was down too", and one action item: probe from outside.

*What if* the gap were counted as up? The report would say "down for 5 seconds", and the team would learn nothing from a 20-minute outage.

## Example 7. What each minute of an incident costs

The incident from exercise 7: 6 minutes to detect, 11 to mitigate, 90% of requests failing meanwhile. How much of a 99.5% SLO's monthly budget did it use, and what would faster detection or an automatic fallback have saved?

```python
slo, requests_per_min = 0.995, 400
budget = (1 - slo) * 30 * 24 * 60 * requests_per_min      # bad requests allowed in 30 days

incident = {"to_detect": 6.0, "to_mitigate": 11.0, "error_share": 0.9}
for name, minutes in (("as it happened", incident["to_mitigate"]),
                      ("if the alert took 2 min", incident["to_mitigate"] - 4),
                      ("if the fallback started itself", 1.0)):
    bad = minutes * requests_per_min * incident["error_share"]
    print(f"{name:31} {bad:5.0f} bad requests = {bad / budget:.1%} of the month's budget")
```

It prints:

```text
as it happened                   3960 bad requests = 4.6% of the month's budget
if the alert took 2 min          2520 bad requests = 2.9% of the month's budget
if the fallback started itself    360 bad requests = 0.4% of the month's budget
```

**Scenario.** *Choosing the postmortem's first action item.* A faster alert saves a third of the damage. A fallback that starts by itself, when the breaker opens, saves nine tenths of it, and nobody has to wake up. Put the automatic fix first and the faster page second.

*What if* this happened every week? Four incidents a month at 4.6% each is almost a fifth of the budget, before any risky release. The budget makes "is this worth fixing?" a question with a number for an answer.
