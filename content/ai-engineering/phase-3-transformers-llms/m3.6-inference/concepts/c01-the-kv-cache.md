---
id: c01
title: "The KV cache: never calculate the same thing twice"
minutes: 60
---

## In plain words

Think of a cashier in a busy supermarket who adds up a long receipt. It would be silly to add every item again from the top each time a new item is scanned. A good cashier keeps the running total and only adds the new item. A model that writes one token at a time can do the same: it keeps the notes it made about earlier tokens, the keys and values, and only works on the new token. Remember: the cache changes the speed, never the answer.

## Concept

Your GPT writes one token at a time. For every new token, the version from Module 3.3 runs the *whole* text through the model again. But the keys and values of the earlier tokens never change: token 5 cannot see token 6, so nothing that comes later changes what was calculated for it. A **KV cache** keeps them. Each step then calculates the keys and values of the new token only, adds them to the cache, and lets the new query look at everything stored.

Every serving system uses one. Without it, writing a long answer would take minutes instead of seconds.

## Deep dive

**What is stored.** For each layer, the keys and values of every token so far, `(batch, heads, tokens, head_dim)` twice. Not the queries: a query is only needed once, by its own token.

**Two phases.** First the prompt goes through in one go, filling the cache: the **prefill**. Then one token per step: the **decode**. Lesson 3 shows that they behave very differently.

**Positions.** With rotary positions, the new token must be turned by the angle of its *real* position, the number of tokens already stored. If you forget it, every new token believes it is at position 0. The text stays fluent, which is why this bug survives so long.

**The mask.** A new token may look at all stored tokens and at itself. If several new tokens come at once, each one only up to itself. `is_causal=True` in PyTorch puts the mask in the top left corner, which is wrong as soon as the cache is not empty. Build the mask from the positions.

**What I measured.** Your M3.3 model, and a model ten times larger with random weights, on two CPU cores, best of three runs. Both give exactly the same tokens with and without the cache.

| Model | Without → with cache | Faster |
|---|---|---|
| Module 3.3: 2.6 million parameters, context 128, 16 + 112 tokens | 0.56 s → 0.20 s | 2.8 times |
| 27 million parameters, context 1,024, 64 + 448 tokens | 62.9 s → 5.1 s | 12.3 times |

The gain grows with the length of the text. Without a cache, the work for the whole answer grows with the *square* of its length. With it, roughly linearly.

**The price: memory.** The cache grows with every token, every layer and every request in the batch. For a large model serving many users, it can take a large share of the GPU's memory, and it decides how many users one GPU can serve (lesson 4).

**Fewer key-value heads.** Llama 3 8B has 32 query heads, but only 8 heads for keys and values, which several query heads share. Its configuration lists exactly this. That makes its cache four times smaller. This is called grouped-query attention, and most new models use it.

## Technical example

How much work is saved for an answer of 500 tokens after a prompt of 200, and how large is the cache of three models?

```python
prompt, reply = 200, 500

# How many times are keys and values of some token calculated?
without = sum(prompt + i for i in range(1, reply + 1))         # every step: all tokens again
with_cache = prompt + reply                                     # every token once
print(f"without a cache: {without:,} key-value calculations; with a cache: {with_cache:,} ({without / with_cache:.0f} times fewer)")

def kv_bytes(layers, kv_heads, head_dim, tokens, bytes_per_number=2):
    return 2 * layers * kv_heads * head_dim * tokens * bytes_per_number

models = {"your GPT (4 layers, 6 heads of 32)": (4, 6, 32), "Llama 3 8B (32 layers, 8 KV heads of 128)": (32, 8, 128),
          "the same without grouped KV heads": (32, 32, 128)}
for name, shape in models.items():
    per_token = kv_bytes(*shape, 1)
    print(f"{name:<44} {per_token / 1024:>6.0f} KiB per token, {kv_bytes(*shape, 8192) / 2 ** 30:5.2f} GiB for 8,192 tokens")
```

Running it prints:

```text
without a cache: 225,250 key-value calculations; with a cache: 700 (322 times fewer)
your GPT (4 layers, 6 heads of 32)                3 KiB per token,  0.02 GiB for 8,192 tokens
Llama 3 8B (32 layers, 8 KV heads of 128)       128 KiB per token,  1.00 GiB for 8,192 tokens
the same without grouped KV heads               512 KiB per token,  4.00 GiB for 8,192 tokens
```

322 times fewer calculations of keys and values. And 1 GiB of cache for a single conversation of 8,192 tokens with Llama 3 8B. Without the shared key-value heads, it would be 4 GiB.

## Real-life scenario

A team adds a cache to its own model and celebrates: ten times faster. A week later, users report that long answers lose the thread: after about 50 tokens they suddenly talk about something else. What if they had compared the logits of every step with and without the cache? The difference was zero for the first token and grew from there: the rotary angle had been calculated from the length of the new piece, always 1, instead of from the position in the text. Since then, the comparison runs as a test on every change.

## Common mistakes

- Turning the new tokens as if they were at position 0.
- `is_causal=True` together with a cache.
- Changing the cache in place, so that two branches of a conversation overwrite each other.
- Forgetting that the cache counts towards the context limit.
- Measuring the speed without checking that the output is unchanged.

## Check yourself

1. Why are queries not stored in the cache?
2. A model has 40 layers, 8 key-value heads of 128 numbers, and stores them in bf16. How large is the cache for 4,000 tokens?
3. What if two users share the same system prompt of 2,000 tokens: what could the server do with the cache?
4. Why does the speedup of the cache grow with the length of the answer?
