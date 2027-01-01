---
id: c04
title: Caching and queues
minutes: 45
---

## In plain words

Think of a buka that keeps a big pot of the stew everybody orders, so most plates are served at once. But the old pot must go when the recipe changes, and one customer's special plate must never be handed to somebody else. Big party orders go on a list that the kitchen works through; a dropped order goes back on the list, and one that keeps failing goes to the manager. The one thing to remember: reuse only what is truly the same, and make every job safe to do twice.

## Concept

Model calls are slow and cost money, and much AI traffic repeats itself: the same questions, the same documents embedded again, the same system prompt at the start of every request. A **cache** remembers results that are safe to reuse. And some AI work is simply too slow for a web request; a **queue** lets the API accept work at once and hand it to workers that do it in the background, retry it when it fails, and set it aside when it keeps failing.

Both are simple ideas with one sharp edge each. A cache's edge is serving something it should not: a stale answer after a policy change, or one tenant's answer to another. A queue's edge is that jobs can run more than once.

## Deep dive

**What to cache, from safest to riskiest:**

1. **Embeddings**, keyed by a hash of the text and the embedding model. The same text always gives the same vector from the same model, so this is safe and saves a lot when you re-index documents that barely changed.
2. **Retrieval results**, keyed by tenant, query and index version. Clear them when the index changes.
3. **Provider prompt caching.** Several model providers cache the processed form of a prompt's opening part and charge less, and respond faster, when the next request starts with exactly the same text. You benefit by putting stable content (system prompt, tool definitions, long reference documents) first and the parts that change (the user's question) last. Check your provider's documentation for its rules and prices.
4. **Whole answers**, keyed by everything the answer depends on: tenant, model, prompt version and the normalised question. Leave any of these out and the cache will happily return an answer written for another tenant or under an old prompt. Add a time-to-live (TTL) so answers expire, and clear entries when the documents behind them change.

**Semantic caching** (reusing an answer when a new question is merely *similar* to an old one, by embedding distance) raises the hit rate and the risk together. "How do I cancel my order?" and "How do I not cancel my order?" can be very close in embedding space. Use it only where a wrong reuse is harmless, with a strict threshold, and measure wrong hits on a labelled sample before trusting it.

**Do not cache what should not be shared.** Answers that depend on the user's own data (their orders, their account) need the user in the key, or should not be cached at all. A cache keyed without the user is a data leak that only appears when two people ask the same question.

**Measure it.** Track hit rate, money saved and, for answer caches, how often a cached answer was later corrected. A cache with a 2% hit rate is complexity for nothing.

**Queues.** The API writes a job and returns `202` with a job id. Workers pull jobs, do them and record the result. The details that matter:

- **At least once.** If a worker crashes after doing the work but before marking it done, the job will be handed out again. Queues almost always promise "at least once", not "exactly once", so every job must be safe to run twice: use idempotency keys (lesson 1), or check whether the work is already done.
- **Retries with backoff** for passing errors (a rate limit, a timeout), and none for permanent ones (a malformed file).
- **A dead-letter list** for jobs that failed too many times, so a person can look, fix the cause and resubmit, instead of the job retrying forever or vanishing.
- **Visibility timeouts** (or leases): a job taken by a worker is hidden from others for a while; if the worker does not finish in time, the job becomes available again.
- **Backpressure.** When jobs arrive faster than workers finish them, the queue grows. Watch its length and the age of the oldest job, and alert on them (Module 5.4).

## Technical example

A cache keyed on the normalised question plus tenant and prompt version, over a small stream of questions:

```python
import hashlib, json

def key(tenant, prompt_version, question):
    q = " ".join(question.lower().strip().rstrip("?").split())
    return hashlib.sha256(json.dumps([tenant, prompt_version, q]).encode()).hexdigest()[:12]

cache, hits, calls = {}, 0, 0
stream = [
    ("kora", "v3", "How long do refunds take?"),
    ("kora", "v3", "how long do refunds   take"),
    ("lumen", "v3", "How long do refunds take?"),
    ("kora", "v4", "How long do refunds take?"),
    ("kora", "v3", "HOW LONG DO REFUNDS TAKE?"),
]
for tenant, version, question in stream:
    k = key(tenant, version, question)
    if k in cache:
        hits += 1
    else:
        calls += 1
        cache[k] = f"answer for {tenant} under {version}"
    print(f"{tenant:5} {version} {k} -> {cache[k]}")
print(f"hits: {hits}, model calls: {calls}")
```

It prints:

```text
kora  v3 e05c61204e71 -> answer for kora under v3
kora  v3 e05c61204e71 -> answer for kora under v3
lumen v3 168d1981dd7c -> answer for lumen under v3
kora  v4 63fd9133bfa5 -> answer for kora under v4
kora  v3 e05c61204e71 -> answer for kora under v3
hits: 2, model calls: 3
```

Normalising the question turns three spellings into one key, while another tenant or a new prompt version gets its own entry.

## Real-life scenario

A travel company cached its assistant's answers for 24 hours to save money, keyed on the question text. One morning the airline partner changed its baggage allowance and the policy document was updated at 9:00. Until 9:00 the next day, customers asking "how many bags can I bring?" got the old answer from the cache, and some paid fees at the airport. The fix had three parts: the key included the version of the documents used, updating a policy document cleared the entries that cited it, and the TTL for policy answers dropped to one hour.

**What if** they had also put the prompt version in the key from the start? The prompt change they shipped the following week would not have needed a full cache flush at peak time.

## Common mistakes

- An answer-cache key that leaves out the tenant, the user, the model or the prompt version.
- No way to clear entries when the source documents change.
- Semantic caching with a loose threshold and no measurement of wrong hits.
- Queue jobs that are not safe to run twice.
- Retrying permanent failures, or retrying forever with no dead-letter list.
- Nobody watching queue length or the age of the oldest job.

## Check yourself

1. Why is caching embeddings safer than caching whole answers?
2. List everything that must be in the key of an answer cache for a multi-tenant assistant.
3. A worker summarises a recording, saves the summary, then crashes before marking the job done. What happens next, and how do you make it harmless?
4. When would you refuse to use a semantic cache?
