# Worked examples: Service architecture and data stores

## Example 1. Which request shape?

| Work | Typical time | Shape |
|---|---|---|
| Classify a support ticket | 1 to 2 s | Synchronous |
| Answer a chat message | 3 to 15 s | Streaming, so the first words appear in under a second |
| Summarise a 2-hour call recording | Minutes | Background job: `202` with a job id, then poll or webhook |
| Re-embed a tenant's 50,000 documents | Tens of minutes | Background job, split into batches |

**Scenario.** *A product manager asks for "the summary to appear when the upload finishes".* That is a background job with a notification, not a request that waits for minutes.

## Example 2. A retry with and without an idempotency key

```python
refunds = []
seen = {}

def create_refund(order, key=None):
    if key in seen:
        return seen[key]
    refunds.append(order)
    response = {"refund": len(refunds), "order": order}
    if key:
        seen[key] = response
    return response

create_refund("K-48213"); create_refund("K-48213")              # response lost, app retries
create_refund("K-77120", key="a1f3"); create_refund("K-77120", key="a1f3")
print(refunds)
```

It prints:

```text
['K-48213', 'K-48213', 'K-77120']
```

**Scenario.** *Finance finds two refunds for one order.* The first pair had no key, so the retry created a second refund; the keyed pair created one.

## Example 3. The answer cache key

| Key | What goes wrong |
|---|---|
| question | Lumen's customer gets Kora's refund policy |
| tenant + question | After the v4 prompt ships, old v3 answers keep coming back |
| tenant + prompt version + model + normalised question, cleared when a cited document changes | Safe to reuse |

**Scenario.** *The cache hit rate drops after you add the prompt version to the key.* That is the cache no longer serving answers it should not; the old hit rate was partly wrong answers.

## Example 4. Four places a tenant can leak

| Store | The check |
|---|---|
| Database | Every query filters on the caller's tenant; RLS as a second wall |
| Vector index | Filter by tenant before ranking, or one index per large tenant |
| Cache | Tenant (and user, for personal answers) in the key |
| Traces and eval sets | Hashed tenant id on every span; eval cases kept per tenant |

**Scenario.** *A security questionnaire asks "how do you isolate customer data?".* Answer per store, and point to the cross-tenant tests that run in CI.
