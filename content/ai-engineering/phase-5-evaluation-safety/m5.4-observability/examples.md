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
