---
id: c01
title: Where the money and the time go
minutes: 45
---

## In plain words

Think of a taxi with a meter. You pay for the distance, and the distance also decides how long the ride takes. With a language model, the words you send and the words that come back are that meter, for money and for time together. Before you try to spend less, keep the receipts: who rode, on which route, how far, and whether they got where they wanted. The one thing to remember: measure the cost of each trip that reached its goal, before you change anything.

## Concept

You cannot cut a cost you have not measured, and with language models the bill and the waiting time both come from the same place: **tokens**. Every request is priced as input tokens times the input price, plus output tokens times the output price. Output tokens are usually several times dearer than input tokens, often four to five times. Prices are quoted per million tokens, so a single request looks free, and a million requests a month is a real line in the budget.

Latency has the same shape. A request's time is roughly:

- **time to first token (TTFT)**: queueing at the provider, plus reading (processing) the input; longer prompts take longer;
- plus **output tokens divided by the generation speed**: a model producing 60 tokens a second needs about 7 seconds for a 400-token reply.

So output length usually dominates total time, and input length dominates TTFT. That one sentence explains most latency work: shorter replies make requests faster, shorter prompts make them start sooner, and streaming (lesson 4) makes the wait feel shorter even when the total is the same.

Before changing anything, build a **ledger**: every model call recorded with tenant, route (which feature), model, input tokens, cached input tokens, output tokens, latency and whether the request succeeded. Module 5.4's traces already carry most of this. From the ledger you can answer the questions that matter: which feature costs most, which customer, how cost per request changed after last week's release.

## Deep dive

**Cost per success, not per request.** A request that fails is not free: the user retries, rephrases or calls support. Divide total cost by the number of *successful* outcomes (a resolved ticket, an accepted answer, a completed task). A cheaper model that halves cost per request but doubles failures has not saved anything. This is also the number to compare with what the feature earns or saves: if a resolved support chat costs 3 cents and a human-handled ticket costs 4 dollars, you have plenty of room; if each answer costs 40 cents and the product is free, you have a problem.

**Where input tokens hide.** Add up a typical prompt and the question is often the smallest part:

| Part | Typical tokens |
|---|---|
| System prompt and tool definitions | 500 to 3,000 |
| Conversation history | 0 to 5,000, growing every turn |
| Retrieved documents | 1,000 to 4,000 |
| The user's question | 20 to 100 |

In an agent (Module 4.5), the whole context is sent again on every step, so a ten-step task pays for the system prompt ten times and the history grows on each step. Agents are often the biggest single item on an AI bill for exactly this reason.

**Where output tokens hide.** Long, polite replies; reasoning tokens from models that think before answering (billed as output even though the user does not see them); and the occasional runaway reply that repeats itself until it hits the limit. One in a hundred runaway replies can be a noticeable share of output cost, and they are also your slowest requests.

**Percentiles, again.** As in Module 5.4, report p50 and p95 latency, not the average. Cost has a tail too: the most expensive 5% of requests (long conversations, many agent steps) can be a third of the bill. Look at the distribution before you optimise the typical case.

**Fixed costs.** If you serve your own models (Module 6.3), cost is mostly GPU hours, whether busy or idle. The arithmetic changes: then the goal is keeping expensive hardware busy, which is a different lesson.

## Technical example

Price one request and see what each part costs and how long it takes:

```python
PRICE = {"input": 3.00, "output": 15.00}      # dollars per million tokens (illustrative)
SPEED = {"ttft": 0.5, "prefill": 0.00012, "tokens_per_second": 60}

parts = {"system prompt": 900, "history (6 turns)": 720, "retrieved chunks (5)": 1750, "question": 40}
output_tokens = 320

input_tokens = sum(parts.values())
cost_in = input_tokens * PRICE["input"] / 1e6
cost_out = output_tokens * PRICE["output"] / 1e6
for name, n in parts.items():
    print(f"{name:22} {n:5} tokens  ${n * PRICE['input'] / 1e6:.5f}")
print(f"{'output':22} {output_tokens:5} tokens  ${cost_out:.5f}")
print(f"total ${cost_in + cost_out:.5f} per request, ${(cost_in + cost_out) * 1_000_000:,.0f} per million requests")
ttft = SPEED["ttft"] + input_tokens * SPEED["prefill"]
total = ttft + output_tokens / SPEED["tokens_per_second"]
print(f"time to first token {ttft:.2f}s, total {total:.2f}s")
```

It prints:

```text
system prompt            900 tokens  $0.00270
history (6 turns)        720 tokens  $0.00216
retrieved chunks (5)    1750 tokens  $0.00525
question                  40 tokens  $0.00012
output                   320 tokens  $0.00480
total $0.01503 per request, $15,030 per million requests
time to first token 0.91s, total 6.24s
```

The question is 40 of 3,410 input tokens. The retrieved chunks cost more than the whole reply, and the reply is about a third of the cost but more than 5 of the 6.2 seconds.

## Real-life scenario

A legal research startup's bill tripled in a month with flat traffic. The team suspected the provider. The ledger showed the truth in an afternoon: a new "research mode" let an agent take up to 25 steps, each resending a 6,000-token context. It was used by 4% of users and accounted for 61% of spend. They capped it at 8 steps, summarised history between steps, and made research mode a paid feature. The bill came back to its old level and the feature became profitable.

**What if** they had not recorded the route on each call? They would have seen a total, not a cause, and probably switched every request to a cheaper model, hurting the 96% of users who were not the problem.

## Common mistakes

- Optimising before measuring which feature, tenant or request type drives the cost.
- Looking at cost per request instead of cost per successful outcome.
- Forgetting that agents resend the whole context on every step.
- Ignoring reasoning tokens and runaway replies in output cost.
- Averaging latency and cost, so the expensive and slow tail stays invisible.

## Check yourself

1. Why does output length usually matter more for total latency than input length?
2. A cheaper model cuts cost per request by 60% but the success rate falls from 90% to 60%. Did cost per success go up or down?
3. Where can input tokens hide in an agent that takes ten steps?
4. List the fields every model call should record in your ledger.
