---
id: c02
title: Memory, weights and the KV cache
minutes: 55
---

## In plain words

Think of a workbench in a tailor's shop. The sewing machine and the tools take a fixed part of the bench. Every garment being worked on needs its own space as well, and a long gown needs more space than a shirt. How many orders the tailor can work on at once depends on the space left after the tools. The one thing to remember: it is not enough that the model fits; the work in progress needs room too.

## Concept

The first question in serving is whether the model fits, and the answer has two parts.

**Weights.** Every parameter is stored as a number. In 16-bit precision (bf16 or fp16) that is 2 bytes, so an 8-billion-parameter model needs about 16 GB and a 70-billion-parameter model about 141 GB. Quantised to 8 bits it is about half that; to 4 bits, about a quarter (lesson 4).

**The KV cache.** When a transformer generates text, each layer computes a **key** and a **value** vector for every token so far, and every later token looks back at them. Recomputing them at every step would be far too slow, so the engine keeps them in GPU memory: the KV cache. Its size per token is

`2 (key and value) × layers × KV heads × head dimension × bytes per number`

For a model shaped like Llama 3 8B (32 layers, 8 KV heads, head dimension 128, 16-bit), that is 131,072 bytes, about 0.13 MB, **per token**. A conversation of 4,000 tokens needs about 0.5 GB. Serving 100 such conversations at once needs 50 GB, more than three times the weights.

So the memory a GPU has left after the weights decides how many sequences it can serve at once, and that decides its throughput (lesson 3). Long contexts are expensive not only in compute but in this memory.

## Deep dive

**Grouped-query attention (GQA).** Older models gave every attention head its own keys and values. Most recent open models share each key/value head between several query heads: 8 KV heads for 32 or 64 query heads. That cuts the KV cache by 4 to 8 times with little loss in quality, which is a large part of why these models are cheaper to serve. When you compare models, compare their KV cache per token, not just their parameter count.

**Fragmentation and PagedAttention.** Early serving systems reserved one long block of memory per request, sized for the longest possible reply. Most replies are shorter, so most of that memory sat empty, and the GPU served far fewer requests than it could. The vLLM paper (Kwon and others, SOSP 2023) introduced **PagedAttention**: the KV cache is stored in small fixed-size blocks, like pages in an operating system, allocated as a sequence grows and freed when it ends. Waste falls to a few percent, more sequences fit, and the paper reports 2 to 4 times the throughput of earlier systems at the same latency. Blocks also let sequences that start with the same prompt share their cached prefix.

**What else uses memory.** The engine needs working memory for activations, and the framework itself takes some. Serving engines let you set the share of GPU memory they may use (often around 90%) and fill the rest with KV cache blocks. If you set a maximum context length, the engine checks that at least one full-length sequence fits.

**More than one GPU.** When the weights do not fit on one GPU, or you want more KV cache space, you can split the model across GPUs. **Tensor parallelism** splits each layer's matrices across GPUs that work on every token together; it needs fast links between them and is used within one machine. **Pipeline parallelism** puts different layers on different GPUs. Two GPUs give you twice the memory, but not quite twice the speed, because they must exchange results at every layer.

**KV cache precision.** Some engines can store the KV cache in 8 bits, halving its size. As with weight quantisation, check quality on your eval set, especially on long inputs.

## Technical example

How many 4,000-token conversations fit beside the weights on one 80 GB GPU, for two model sizes and three precisions:

```python
def kv_per_token(layers, kv_heads, head_dim, nbytes=2):
    return 2 * layers * kv_heads * head_dim * nbytes

models = {"8B": (8.0e9, 32), "70B": (70.6e9, 80)}       # parameters, layers (8 KV heads, head_dim 128)
precision = {"bf16": 2.0, "int8": 1.0, "int4": 0.5}
gpu_bytes, usable, context = 80e9, 0.9, 4000

for name, (params, layers) in models.items():
    kv = kv_per_token(layers, 8, 128)
    print(f"{name}: KV cache {kv / 1e6:.3f} MB per token, {kv * context / 1e9:.2f} GB per conversation")
    for p, b in precision.items():
        weights = params * b
        free = gpu_bytes * usable - weights
        n = int(free // (kv * context)) if free > 0 else 0
        print(f"  {p:5} weights {weights / 1e9:6.1f} GB -> {n:3} conversations")
```

It prints:

```text
8B: KV cache 0.131 MB per token, 0.52 GB per conversation
  bf16  weights   16.0 GB -> 106 conversations
  int8  weights    8.0 GB -> 122 conversations
  int4  weights    4.0 GB -> 129 conversations
70B: KV cache 0.328 MB per token, 1.31 GB per conversation
  bf16  weights  141.2 GB ->   0 conversations
  int8  weights   70.6 GB ->   1 conversations
  int4  weights   35.3 GB ->  27 conversations
```

The 70B model in 16-bit does not fit at all, and in 8-bit it fits with room for just one conversation; in 4-bit it has room for 27. The 8B model in 16-bit holds 106.

## Real-life scenario

A team load-tested a 70B model on two 80 GB GPUs with short test prompts, and it handled 40 concurrent users easily. In production, users pasted long documents and conversations ran to 12,000 tokens. Each sequence's KV cache was now three times larger, the engine could hold far fewer sequences at once, requests queued, and time to first token went from under a second to over ten at busy times. They re-ran the load test with production-shaped prompts, set a maximum context length, summarised long histories (Module 6.2), and added a third replica.

**What if** they had calculated the KV cache for their real context lengths before the load test? They would have seen that 40 users with 12,000-token contexts needed more memory than the two GPUs had left after the weights.

## Common mistakes

- Checking only that the weights fit.
- Load tests with short prompts when real prompts are long.
- Comparing models by parameter count but not by KV cache per token.
- Setting a maximum context length far above what users need, which reduces how many sequences fit.
- Assuming two GPUs give twice the speed.

## Check yourself

1. Write the formula for KV cache bytes per token and compute it for a model with 40 layers, 8 KV heads and head dimension 128.
2. Why did PagedAttention increase throughput?
3. Why does grouped-query attention make a model cheaper to serve?
4. A model's weights fit on one GPU with 10 GB to spare. What decides whether that is enough?
