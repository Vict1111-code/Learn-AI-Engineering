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
