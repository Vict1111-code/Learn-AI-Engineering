---
id: c04
title: "Serving many users: batches, memory and context windows"
minutes: 60
---

## In plain words

A danfo bus in Lagos costs almost the same to drive with two passengers or with fourteen, so the driver waits until it is full. Each passenger waits a little longer, but the bus carries many more people per trip. A GPU serving a model is like that bus: a step costs about the same for one user or for dozens, so the server puts many requests into one batch. The trick of modern servers is to let a new passenger board as soon as someone gets off, instead of waiting for the whole bus to empty. Remember: bigger batches serve more users, and each user waits a little longer, so you choose the balance on purpose.

## Concept

One user wants the fastest answer. A company wants to serve as many users per GPU as possible. Putting more requests into a batch serves more users at once, and each one waits a little longer. The memory for their caches decides how many fit at all. And the context window, the largest number of tokens a model may see, decides how much memory each one may take.

## Deep dive

**Latency against throughput.** My model with 27 million parameters, one decode step at position 256, batch sizes from 1 to 64. On a shared CPU, two runs differed by up to 50%, so here are both:

| Batch | One step | Tokens per second for the server |
|---|---|---|
| 1 | 9 to 14 ms | 73 to 109 |
| 4 | 17 to 26 ms | 154 to 231 |
| 16 | 45 to 51 ms | 317 to 354 |
| 64 | 125 to 168 ms | 381 to 510 |

From 1 to 64, the server writes 3.5 to 5 times as many tokens per second, while every single user waits 9 to 12 times longer per token. A CPU gains less from batching than a GPU, whose decode is limited much more strongly by reading the weights. The shape is the same: a batch size is a decision between the two.

**What to measure.** The time to first token and the time per output token, as **percentiles**, not as means. The median says what a normal user feels. The p95 says what one user in twenty feels, and that is who complains.

**Continuous batching.** Requests do not arrive together and do not end together. Modern servers add new requests to the running batch at every step and remove finished ones, instead of waiting until the whole batch is done.

**Memory decides the batch.** The weights take a fixed amount. The rest is for caches. The paper behind vLLM describes this problem: the cache of each request is large and grows and shrinks over time. If every request reserves memory for the full context in advance, most of it stays empty, because most answers are short. Their PagedAttention stores the cache in small blocks, like the pages of an operating system, and they report almost no waste in cache memory.

**Context windows.** The largest context is a limit of the model *and* a cost. Each token of context costs cache memory for as long as the request lives, and attention over a long context costs time in every decode step. In my measurement, one decode step took about 8 to 14 ms at position 256 and 21 ms at position 1,023. And as you saw in Module 3.2, a model is not necessarily good at the full length it allows.

**Your rule of thumb.** Plan the memory first, then the batch, then check the percentiles against what your product needs.

## Technical example

An 8 billion model in bf16 on an 80 GB GPU, with 10% kept free. How many requests fit, and how much is wasted when every request reserves its full context?

```python
gib = 2 ** 30
gpu, weights = 80 * gib, 16 * gib                 # an 8 billion model in bf16 on an 80 GB card
per_token = 131_072                               # Llama 3 8B, bf16
free = gpu * 0.9 - weights

for context in (2048, 8192, 32768):
    print(f"reserve the full context of {context:>6,} for every request: {int(free // (per_token * context)):>4} requests fit")

# Invented lengths: real requests are often much shorter than the context they reserve.
lengths = [300, 900, 1500, 450, 2600, 700, 1200, 350]
used = sum(lengths) / len(lengths)
print(f"mean real length {used:.0f} of 8,192 reserved: {1 - used / 8192:.0%} of the reserved cache is never used")
print(f"if the cache grows in small blocks instead: about {int(free // (per_token * used))} requests of that mean length fit")
```

Running it prints:

```text
reserve the full context of  2,048 for every request:  224 requests fit
reserve the full context of  8,192 for every request:   56 requests fit
reserve the full context of 32,768 for every request:   14 requests fit
mean real length 1000 of 8,192 reserved: 88% of the reserved cache is never used
if the cache grows in small blocks instead: about 458 requests of that mean length fit
```

With a context of 8,192 reserved for each request, 56 requests fit. But the invented requests use 1,000 tokens on average, so 88% of the reserved memory stays empty. A cache that grows in small blocks would fit about 458 such requests, eight times as many, on the same GPU.

## Real-life scenario

A startup launches a chat app on one GPU. In tests with five users it is fast. On launch day, 300 people use it at once. The median answer is still fine, but the p95 of the time to first token is 40 seconds, and the server sometimes runs out of memory. What if they had planned with the numbers above? They had allowed 32,000 tokens of context for every request, so only about 14 fit at once, and the others waited in a queue. They lower the limit to 8,000, switch to a server that stores the cache in blocks, and show the p95 on their dashboard.

## Common mistakes

- Reporting the mean latency only.
- Measuring with one user and planning for many.
- Reserving the full context for every request.
- Choosing the largest context because the model allows it.
- Forgetting that a long system prompt is paid for by every request.

## Check yourself

1. Why does throughput rise with the batch while each user gets slower?
2. What is the p95 of a time, and why is it more useful than the mean for users?
3. Your GPU has 24 GB, the weights need 14 GB, and each token costs 0.1 MB of cache. How many tokens fit, in total over all users, with 10% kept free?
4. What if all users share the same long system prompt? How could the server save memory?
