# Worked examples: Launch Kora Assist

## Example 1. The launch check, layer by layer

| Layer | Checks it turns green |
|---|---|
| The edge | health, readiness, 404, 401, 400, one log entry per request, request ids |
| Isolation | only the caller's articles, the right article, per-tenant idempotency |
| Retries | same Idempotency-Key, same answer, no new model call |
| Protection | 429 with Retry-After for a burst, the other tenant unaffected |
| Cost | half the baseline cost with quality of at least 0.97 |
| Resilience | answers through the outage, the sick model left alone, back after recovery |
| Shipping | Dockerfile, workflow and SLO checks |

**Scenario.** *"Can I start with the cost layer? It's the interesting one."* You can, but every cost measurement will be noisy while requests still crash or leak across tenants. The edge and isolation layers are an hour of work and make every later result trustworthy.

## Example 2. A question with an email in it

```python
import re
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
question = "My kettle arrived damaged. My email is ada@example.com."
clean = " ".join(EMAIL.sub("[email]", question).lower().split())
print(clean)
print("safe to log, cache and send to the model:", "@" not in clean)
```

It prints:

```text
my kettle arrived damaged. my email is [email].
safe to log, cache and send to the model: True
```

The same cleaned text is used for the cache key and the prompt, and the log line stores no question text at all.

## Example 3. Ready or not

| Large model breaker | Small model breaker | `/readyz` | Why |
|---|---|---|---|
| closed | closed | 200 | everything works |
| open | closed | 200 | complex questions go to the small model for now |
| open | open | 503 | nothing can answer; send traffic to another instance |

**Scenario.** *"Should readiness fail when the large model is down?"* No: the service still answers, a little less well. Marking every instance unready would take the whole service down to protect it from a partial outage.

## Example 4. Cost at ten times the traffic

| Item | Now (per day) | Ten times | Note |
|---|---|---|---|
| Requests | 20,000 | 200,000 | from the launch check's replay, scaled |
| Cache hit rate | about 27% | about 45% | popular questions repeat more as traffic grows |
| Model cost | about $16 | about $120 | grows less than tenfold because of the cache |
| Servers | 2 small | 4 to 6 small | the service is light; models are remote |

Self-hosting the small model (Module 6.3) would start to pay off only when its share of the bill is large and steady; at these numbers, the large model dominates the bill, and it is the one you would not self-host first.
