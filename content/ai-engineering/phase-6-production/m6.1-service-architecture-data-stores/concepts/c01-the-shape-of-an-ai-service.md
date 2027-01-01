---
id: c01
title: The shape of an AI service
minutes: 50
---

## In plain words

Think of a busy restaurant. A waiter takes the orders, the kitchen cooks, the store room holds the food, a warming shelf keeps the dishes that many people order, and a big party order gets a ticket and is cooked later. A good waiter tells you at once when the kitchen cannot make something, and does not cook your order twice because you asked twice. When the kitchen is slow, the waiter still comes back before you give up. The one thing to remember: most of a service is what happens around the cooking, the waiting, the repeating and the polite "sorry, not today".

## Concept

A notebook that calls a model is a prototype. A **service** is the same idea behind an API that many people and programs call at once, that stays up when one part is slow, and that does the right thing when a request is repeated, cut off half-way or arrives at the same time as another. Most of the work of putting AI into production is this service layer, not the model.

A typical AI service has five parts:

1. **The API layer.** Checks who is calling, validates the input, and turns requests into work. It keeps no state of its own, so you can run several copies behind a load balancer.
2. **The model gateway.** One place that calls model providers, with timeouts, retries, fallbacks to another model, cost tracking and the prompt version recorded on every call.
3. **Data stores.** A relational database for users, conversations, messages and feedback (lesson 2) and a vector store for retrieval (lesson 3).
4. **A cache.** For answers, embeddings and search results that are safe to reuse (lesson 4).
5. **A queue and workers.** For anything too slow for a web request (lesson 4).

Requests come in three shapes, and choosing the right one is your first design decision:

- **Synchronous.** The client waits for the full answer. Fine for work that takes a few seconds, such as a short answer or a classification.
- **Streaming.** The client receives tokens as the model produces them, usually over Server-Sent Events. The total time is the same, but the user sees the first words in under a second instead of staring at a spinner. Chat interfaces use this.
- **Background job.** The API accepts the work, returns `202 Accepted` with a job id at once, and the client checks back later or gets a webhook. Use this for anything that takes longer than people will wait or than your platform allows a request to run: summarising an hour of audio, re-embedding 50,000 documents, running a nightly eval.

## Deep dive

**Timeouts at every hop.** A request crosses several hops: client to API, API to model, API to database. Each needs a timeout, and they must nest: if the client gives up after 30 seconds, the API should give up on the model before that, so it can return a clear error instead of being cut off. Think of it as a **time budget**: the request has 30 seconds, retrieval may spend 2, the model 20, leaving room to save the result and reply.

**Retries, with backoff and jitter.** Some failures pass on their own: a rate limit, a dropped connection, a provider having a bad minute. Retry those, but wait longer each time (exponential backoff) and add randomness (jitter) so a thousand clients that failed together do not all retry in the same millisecond and knock the provider over again. The AWS Builders' Library article on timeouts and retries explains this well. Never retry errors that will not change: a `400` for a malformed request, a `401`, a content-policy refusal. And cap the total, so retries cannot eat the whole time budget.

**Idempotency.** Retries create a new problem: was the first attempt actually processed? If a phone sends "create a refund", the server does it, and the response is lost on a bad network, the phone retries and the customer gets two refunds. The fix is an **idempotency key**: the client sends a unique key (a random UUID) with each logical request and reuses it on retries. The server stores the key with its response; a repeat gets the stored response back instead of doing the work again. Stripe's API is the classic example: it saves the status code and body of the first request for a key (including server errors), removes keys after at least 24 hours, and returns an error if the same key comes back with different parameters. In this module's exercise you make a different choice, and do not remember responses of `500` or above, so a retry after a passing server error tries again. Both choices are defensible; what matters is that you choose and document it.

**Validation and status codes.** Reject bad input early and clearly: `422` for a message that is empty, `413` for one too long to process, `401` when the caller is not authenticated, `403` when they are but may not do this, and `404` for anything that is not theirs (lesson 5 explains why not `403`). Limit sizes before you send anything to a model; a 2 MB paste can cost real money.

**Keep the API layer stateless.** Conversations, jobs and idempotency records live in the stores, never in a Python dictionary inside one server process. Then you can restart, scale out and deploy without losing anything.

## Technical example

Compute the waits for retries with exponential backoff and "full jitter" (a random wait between 0 and the backoff), and check that they fit the time budget:

```python
import random

def backoff_waits(attempts, base=0.5, cap=8.0, seed=7):
    rng = random.Random(seed)
    waits = []
    for n in range(attempts):
        ceiling = min(cap, base * 2 ** n)
        waits.append(round(rng.uniform(0, ceiling), 2))
    return waits

budget = 30.0
model_timeout = 6.0
waits = backoff_waits(4)
worst_case = 5 * model_timeout + sum(waits)
print("ceilings:", [min(8.0, 0.5 * 2 ** n) for n in range(4)])
print("waits:", waits)
print(f"worst case for 1 try + 4 retries: {worst_case:.1f}s, budget {budget}s, fits: {worst_case <= budget}")
print(f"with 3 retries: {4 * model_timeout + sum(waits[:3]):.1f}s")
```

It prints:

```text
ceilings: [0.5, 1.0, 2.0, 4.0]
waits: [0.16, 0.15, 1.3, 0.29]
worst case for 1 try + 4 retries: 31.9s, budget 30.0s, fits: False
with 3 retries: 25.6s
```

Four retries with a 6-second model timeout do not fit a 30-second budget, so either allow fewer retries or a shorter timeout per try. Doing this sum on paper catches a design that cannot work before users find it.

## Real-life scenario

A meal-planning app called a model to build a weekly plan, synchronously, inside a request with a 10-second timeout. On a quiet day it took 6 seconds. On Monday evenings, when everyone planned their week, the provider slowed to 12 seconds, requests timed out, the app retried three times, and each retry started a fresh 12-second generation that was then thrown away. The bill for Monday was four times the usual and most users still got an error. The fix was to make plan generation a background job: the API returned `202` with a job id, the app showed "your plan is cooking" and polled, and each job ran once, with its own retry policy.

**What if** they had only raised the timeout to 30 seconds? Monday would have worked, slowly, until the next slowdown, and every waiting request would have held a server connection the whole time.

## Common mistakes

- No timeout on the model call, so one stuck request holds a connection for minutes.
- Retrying everything, including `400` and `401`, or retrying with no wait.
- Retries without idempotency on anything that writes: duplicate refunds, double charges, two copies of a message.
- Keeping conversation state in server memory, so a restart or a second server loses it.
- A synchronous endpoint for work that takes a minute.

## Check yourself

1. Which of these should be a background job: "translate this sentence", "summarise this 2-hour meeting", "answer this support question"? Why?
2. Why add jitter to backoff, not just wait 1, 2, 4 seconds?
3. A client retries with the same idempotency key but a different amount. What should the server do, and why?
4. Your API gives requests 30 seconds. Propose timeouts for retrieval, the model and the database.
