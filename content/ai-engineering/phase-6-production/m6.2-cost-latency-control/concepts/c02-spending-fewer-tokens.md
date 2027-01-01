---
id: c02
title: Spending fewer tokens
minutes: 45
---

## In plain words

Think of sending parcels that you pay for by weight. Before you look for a cheaper courier, take out what the parcel does not need: the thick manual printed again in every box, the old letters nobody will read. Ask the other side to reply on one page, not ten, because a long reply costs more and takes longer to arrive. Parcels that can wait until next week go on the slow, cheap van. The one thing to remember: the cheapest word is the one you never send.

## Concept

The cheapest token is the one you do not send. Before you change models, look at what each request carries and what each reply produces. Trimming tokens is usually the safest saving there is: done carefully, quality does not change at all, and requests get faster too.

The levers, roughly from safest to riskiest:

1. **Cache what repeats**: the stable start of the prompt (provider prompt caching), whole answers to repeated questions, embeddings (Module 6.1, lesson 4).
2. **Cap the output**: a `max_tokens` limit sized for the longest good reply, so runaway replies stop early.
3. **Send less context**: fewer retrieved chunks, less history, shorter instructions.
4. **Ask for shorter replies**: concise answers, structured output instead of prose.
5. **Batch what can wait** at a discount.

## Deep dive

**Prompt caching.** Many providers keep the processed form of a prompt's beginning for a few minutes and charge much less for it when the next request starts with exactly the same tokens. With OpenAI it is automatic for long prompts; with Anthropic you mark the cacheable part, pay a little extra when it is first written and about a tenth of the normal price when it is read. Either way the rule is the same: **put what never changes first** (system prompt, tool definitions, long reference documents) and what changes last (the conversation and the question). A timestamp or a user's name at the top of the system prompt breaks the cache for every request. The caching pages in Module 4.7's resources give the details and prices.

**Cap the output, then size it.** Look at the distribution of reply lengths for each route. Set the cap a comfortable margin above the longest good reply (for example the 99th percentile plus 30%), not at the model's maximum. Replies that hit the cap should be rare; count them, because a cap that is too tight cuts good answers off in the middle, which is worse than a long answer.

**Retrieval: fewer, better chunks.** Measure recall at different `top_k` values (Module 4.3). Often the right answer is in the top 3 almost every time, and chunks 4 to 8 add cost and distraction. A reranker that picks 3 good chunks from 20 candidates beats sending all 20.

**History: keep what is needed.** Most follow-up questions need the last few turns. Keep the last N turns verbatim and, for long conversations, replace older turns with a short summary that the model wrote earlier (and that you store). Exercise 2 builds a budgeter that decides what fits.

**Shorter replies.** Ask for them: "answer in at most three sentences unless the user asks for detail". For machine-read outputs, structured output (JSON with the fields you need) is shorter and easier to check than prose. For reasoning models, use the lowest reasoning effort that meets your quality bar.

**Batch.** Work that nobody is waiting for (nightly summaries, evaluation runs, re-labelling) can go through a batch interface. OpenAI's Batch API, for example, costs 50% less and completes within 24 hours.

**Measure every change on your eval set.** Each lever can hurt quality if pushed too far: a top_k of 1 misses answers, two turns of history break follow-ups, a tight cap truncates. The project makes you find, for each setting, the smallest value that loses nothing, and to see how sharply quality falls one step beyond it.

## Technical example

The effect of three safe changes on the same request mix:

```python
def cost(system, history, chunks, output, cached_system=False):
    inp = 3.00 / 1e6
    sys_cost = system * (0.30 / 1e6 if cached_system else inp)
    return sys_cost + (history + chunks + 40) * inp + output * 15.00 / 1e6

before = cost(900, 10 * 120, 5 * 350, 320)
steps = [
    ("cache the system prompt", cost(900, 10 * 120, 5 * 350, 320, True)),
    ("+ top_k 5 -> 3", cost(900, 10 * 120, 3 * 350, 320, True)),
    ("+ history 10 -> 4 turns", cost(900, 4 * 120, 3 * 350, 320, True)),
    ("+ replies 320 -> 220 tokens", cost(900, 4 * 120, 3 * 350, 220, True)),
]
print(f"{'before':30} ${before:.5f}")
for name, c in steps:
    print(f"{name:30} ${c:.5f}  ({1 - c / before:.0%} saved)")
```

It prints:

```text
before                         $0.01647
cache the system prompt        $0.01404  (15% saved)
+ top_k 5 -> 3                 $0.01194  (28% saved)
+ history 10 -> 4 turns        $0.00978  (41% saved)
+ replies 320 -> 220 tokens    $0.00828  (50% saved)
```

None of these changes touches the model, and together they cut the cost of the request in half.

## Real-life scenario

An e-commerce assistant put the current date and time on the first line of its 2,000-token system prompt "so the model knows what day it is". Prompt caching never hit, because the first line changed every second. Moving the date to the end of the prompt, next to the question, made the cache hit on almost every request. Input cost fell by about 40% and time to first token improved, with no change to any answer.

**What if** they had moved the date but also kept a per-user greeting at the top? The cache would still have missed for every user's first request each few minutes, and they would have wondered why the saving was smaller than promised. Check the cache hit rate the provider reports, not just the price list.

## Common mistakes

- Dynamic content (dates, names, request ids) at the start of the prompt, breaking prompt caching.
- No output cap, or a cap so tight that good answers are cut off.
- Retrieving 8 or 10 chunks "to be safe" without measuring recall at smaller values.
- Sending the full conversation forever.
- Trimming context without re-running the eval set.

## Check yourself

1. Why must the stable part of the prompt come first for prompt caching to work?
2. How would you choose `max_tokens` for a route?
3. Your recall at top_k 3 is 0.97 and at top_k 5 is 0.98. What would you choose, and what else would you check?
4. Which of your app's workloads could go through a batch interface?
