# Worked examples: Observability

## Example 1. What goes on the root span

| Attribute | Example | Lets you answer |
|---|---|---|
| `route` | `refund` | Which kind of request is affected? |
| `prompt_version` | `v7` | Did a prompt change cause this? |
| `gen_ai.request.model` (on model spans) | `model-small` | Did a model switch cause this? |
| `index` (on retrieval spans) | `kb-2027-01` | Did a data refresh cause this? |
| `tenant` (hashed) | `t_9f2c…` | Is it one customer or everyone? |
| `feedback` | `down` | Did users notice? |

**Scenario.** *An incident review asks "what changed on Wednesday?".* With these attributes the answer is a group-by. Without them it is a meeting.

## Example 2. Reading a slow trace

```text
request                 14,000 ms
  tool.order_lookup     10,000 ms   status=timeout
  llm.step1              2,180 ms
  llm.step2              1,550 ms
```

**Scenario.** *Someone proposes a faster model to fix latency.* The model accounts for under 4 of the 14 seconds. Fix the tool's timeout (fail fast after 2 seconds and tell the user) first.

## Example 3. One alert, three versions

| Rule | Problem |
|---|---|
| Error rate above 1% for 5 minutes | Fires at night on 1 failure in 20 requests; gets muted |
| Daily error rate above 5% | Fires a day late, after thousands of users were affected |
| Error rate above 20% for 2 consecutive hours, at least 20 requests an hour, per tool | Catches a failing dependency within about 2 hours, with few false alarms |

**Scenario.** *The on-call engineer asks to delete the alert that keeps paging them.* Fix the rule, not the pager: add a traffic minimum, persistence and grouping.

## Example 4. Redaction, both ways

```python
import re

def redact(text):
    text = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[EMAIL]", text)
    return re.sub(r"\+?\d[\d\s-]*\d", lambda m: "[PHONE]" if sum(c.isdigit() for c in m.group()) >= 10 else m.group(), text)

print(redact("K-48213 arrived broken, email ada@example.com or call 0803 555 0142, refund 25000 naira"))
```

It prints:

```text
K-48213 arrived broken, email [EMAIL] or call [PHONE], refund 25000 naira
```

**Scenario.** *A vendor asks for "the raw logs" to investigate a complaint.* Send the redacted export; the order id and amount they need are still there.

## Example 5. From incident to eval

| Incident | Offline eval case added | Online check added |
|---|---|---|
| Refund prompt v7 loops | 5 refund questions with a 2-model-call budget | Cost per trace by prompt version, alert at 2x baseline |
| Order lookup timeouts | A tool fake that times out; the agent must apologise and not retry forever | Tool error rate per tool, 2 hours over 20% |
| New index returns nothing | Questions whose answers must cite a passage | Share of retrievals with zero results, per index |

**Scenario.** *The postmortem ends with "be more careful with prompt changes".* That changes nothing. A failing eval case and an alert do.

## Example 6. The average hides the slow customers

Twenty requests per route from one day. Compare the mean with the median (p50) and p95, using the nearest-rank percentile of exercise 2 (lesson 2).

```python
import math

latencies = {   # ms, one day, invented
    "delivery": [900, 1100, 1200, 1250, 1300, 1400, 1500, 1600, 1700, 1800,
                 1900, 2000, 2100, 2200, 2300, 2500, 2700, 3000, 3200, 3400],
    "refund": [800, 900, 950, 1000, 1000, 1100, 1100, 1200, 1200, 1300,
               1300, 1400, 1400, 1500, 1600, 1700, 1800, 9000, 14000, 15000],
}


def percentile(values, q):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(q / 100 * len(ordered)) - 1)]


for route, values in latencies.items():
    mean = sum(values) / len(values)
    print(f"{route:8} mean {mean:5.0f} ms   p50 {percentile(values, 50):5} ms   p95 {percentile(values, 95):5} ms")
```

It prints:

```text
delivery mean  1952 ms   p50  1800 ms   p95  3200 ms
refund   mean  2962 ms   p50  1300 ms   p95 14000 ms
```

The refund route's median is faster than delivery's, yet one refund customer in twenty waits 14 seconds or more. Its mean, about 3 seconds, describes nobody: not the many fast answers and not the three very slow ones.

**Scenario.** *The weekly report says "average latency 2.5 seconds, fine".* Customers who waited 15 seconds for a refund answer disagree. Put p95 per route on the dashboard, and open the slow traces: here they are probably a tool that times out.

*What if...?* you had 20 requests in a whole day? Then p95 is one request, and one bad minute moves it. Percentiles need traffic; report the count next to them.

## Example 7. One customer, many traces, no name

Support wants to know whether one customer keeps getting bad refund answers, without the logs holding customer ids. A keyed pseudonym (lesson 3 and exercise 7) gives the same token for the same customer every time.

```python
import hashlib
import hmac

KEY = b"kept-in-the-secret-store"   # never written to the logs


def pseudonym(user_id):
    return "u_" + hmac.new(KEY, user_id.encode(), hashlib.sha256).hexdigest()[:10]


traces = [("C-1042", "refund", "down"), ("C-2210", "delivery", "up"),
          ("C-1042", "refund", "down"), ("C-1042", "refund", "down")]
for user, route, feedback in traces:
    print(pseudonym(user), route, feedback)
```

It prints:

```text
u_30bc60f281 refund down
u_6da02a8c97 delivery up
u_30bc60f281 refund down
u_30bc60f281 refund down
```

The same customer shows up three times with a thumbs-down on refunds, and nothing in these lines says who they are. Without the key, which lives in the secret store and not in the logs, nobody can turn `u_30bc60f281` back into `C-1042`.

**Scenario.** *A vendor asks for a user column to group their analysis.* Give them pseudonyms. If the export leaks, the tokens do not lead back to people, and rotating the key breaks any link someone managed to build.

*What if...?* you hashed the id without a key? Customer ids follow a pattern, so anyone could hash `C-0001` to `C-9999` and match every token in a minute. The key is what makes it private.

## Example 8. Splitting a cost jump by every attribute

At 11:00 the cost per request nearly doubles. Before reading traces, split the same numbers by each attribute on the root span (lesson 4, step 2, and exercise 6).

```python
from collections import defaultdict

traces = ([{"hour": 10, "prompt": "v6", "route": "refund", "cost": 0.004}] * 40
          + [{"hour": 11, "prompt": "v6", "route": "delivery", "cost": 0.003}] * 50
          + [{"hour": 11, "prompt": "v7", "route": "refund", "cost": 0.019}] * 30
          + [{"hour": 11, "prompt": "v6", "route": "refund", "cost": 0.004}] * 10)

for attr in ("hour", "route", "prompt"):
    groups = defaultdict(list)
    for t in traces:
        groups[t[attr]].append(t["cost"])
    line = ", ".join(f"{v}: {sum(c) / len(c) * 1000:.1f}" for v, c in sorted(groups.items()))
    print(f"US$ per 1,000 requests by {attr:6} -> {line}")
```

It prints:

```text
US$ per 1,000 requests by hour   -> 10: 4.0, 11: 8.4
US$ per 1,000 requests by route  -> delivery: 3.0, refund: 9.6
US$ per 1,000 requests by prompt -> v6: 3.5, v7: 19.0
```

By hour, something happened at 11. By route, refunds cost more. By prompt version, v7 costs about five times v6, and v7 only runs on refunds. The prompt change is the suspect; the route is just where it lives.

**Scenario.** *The team's first idea is "the model provider raised prices".* Then every prompt and route would cost more, and v6 refunds at 11:00 still cost what they did at 10:00. Open three v7 refund traces next: maybe it loops, or the cache stopped working.

*What if...?* the root span had no `prompt_version`? Then the split stops at "refunds got expensive at 11:00", and someone must compare deploy logs by hand. Record the attributes you will want to group by before the incident.
