---
id: c03
title: "Prefill and decode: two very different jobs"
minutes: 60
---

## In plain words

A new teacher reads a whole class's essays in one sitting, quickly, because all the pages are there at once. Writing the feedback is slower: one sentence at a time, and each sentence must wait for the one before. A model does the same two jobs. Reading the prompt (prefill) handles all its tokens together and keeps the chip busy with arithmetic. Writing the answer (decode) makes one token at a time, and most of that time goes into fetching the model's weights from memory. Remember: reading is limited by arithmetic, writing by memory, so they get faster in different ways.

## Concept

Reading the prompt and writing the answer use the same model, but they are different kinds of work. In the **prefill**, all tokens of the prompt go through at once: a lot of calculation, done in parallel. In the **decode**, one token goes through per step: very little calculation, but all the weights of the model must still be read from memory, every single step. The first is limited by how fast the chip calculates. The second, by how fast it can read.

## Deep dive

**My measurement.** The model with 27 million parameters and a context of 1,024, on two CPU cores:

| Job | Time | Per token |
|---|---|---|
| prefill of 1,024 tokens | 470 ms | 0.46 ms |
| decode of one token after 1,023 | 20.7 ms | 20.7 ms |

Per token, the prefill is about 45 times cheaper. The model is the same, and the work per token is about the same too. The difference is how much of it can be done at once.

**Why decode is slow: reading.** A step of the decode does about two operations for every parameter, and must read every parameter once. A chip that can calculate far more per second than it can read then waits most of the time. NVIDIA's data sheet gives the H100 SXM 3.35 TB/s of memory bandwidth and, as you saw in Module 3.4, 989 teraFLOPS for dense bf16. That is almost 300 operations for every byte it reads. A decode with one user does one operation per byte, and leaves almost all of that power unused.

**The way out: more tokens per read.** If 32 users are decoded in the same step, the weights are read once for all of them: 32 operations per byte, nearly for free. This is **batching**, and lesson 4 is about its price.

**Two numbers for the user.** The prefill decides the **time to first token**. A long prompt with documents makes it long. The decode decides the **time per output token**, how fast the text appears. Users notice both, in different ways.

**Speculative decoding.** A small, fast model guesses several tokens. The large model then checks all of them in *one* step, as in a prefill, and keeps the ones it agrees with. Its authors show that the result is exactly what the large model would have written alone, and report a speedup of 2 to 3 times on T5-XXL. It works because checking several tokens costs about as much as writing one.

**Making reading cheaper.** If the weights take fewer bytes, a decode step reads less. That is why models are often served with 8 or 4 bits per weight instead of 16. You will see this in Phase 6.

## Technical example

How many operations per byte of weights, and what limits each job, for a model with 8 billion parameters on an H100.

```python
params = 8e9                      # a model with 8 billion parameters, in bf16
weight_bytes = 2 * params
flops_per_second, bytes_per_second = 989e12, 3.35e12     # H100 SXM data sheet: dense bf16, memory bandwidth
print(f"the GPU can do {flops_per_second / bytes_per_second:.0f} operations for every byte it reads")

for name, tokens in (("decode, 1 user", 1), ("decode, 32 users", 32), ("prefill of 2,000 tokens", 2000)):
    flops = 2 * params * tokens                          # one multiply and one add per parameter and token
    compute = flops / flops_per_second
    memory = weight_bytes / bytes_per_second             # all weights are read once per step
    limit = "memory" if memory > compute else "compute"
    print(f"{name:<24} {flops / weight_bytes:>5.0f} operations per byte; at least {max(compute, memory) * 1000:6.1f} ms, limited by {limit}")
```

Running it prints:

```text
the GPU can do 295 operations for every byte it reads
decode, 1 user               1 operations per byte; at least    4.8 ms, limited by memory
decode, 32 users            32 operations per byte; at least    4.8 ms, limited by memory
prefill of 2,000 tokens   2000 operations per byte; at least   32.4 ms, limited by compute
```

A decode step takes at least 4.8 ms, whether for 1 user or for 32: in both cases, the time to read 16 GB decides. The prefill of 2,000 tokens does 2,000 operations per byte and is limited by calculation. These are lower limits from the data sheet. Real systems are slower, but the shape stays.

## Real-life scenario

A team runs a document assistant. Users complain that the first word takes 8 seconds, but then the answer comes quickly. The team buys a faster GPU, and the first word now takes 7 seconds. What if they had measured the two phases separately? The prompt contained 30 pages of documents, 25,000 tokens. The prefill was the problem, not the decode. They send only the five most relevant pages (Phase 4 shows how) and keep the cache of the fixed system prompt. The first word now takes under a second.

## Common mistakes

- One number for "speed", without separating prefill and decode.
- Expecting a faster chip to speed up the decode of one user.
- Comparing tokens per second for different prompt lengths.
- Forgetting that the cost of the prefill grows with the prompt.
- Believing that speculative decoding changes the output. Done correctly, it does not.

## Check yourself

1. Why does a decode step for 32 users take hardly longer than for one?
2. A user sends a prompt of 10,000 tokens and wants 50 tokens back. Which phase dominates the waiting time?
3. What if the small model in speculative decoding is often wrong? What happens to the speed and the output?
4. Why does a model with 4 bits per weight decode faster even if it calculates in 16 bits?
