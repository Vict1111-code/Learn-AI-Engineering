---
id: c03
title: Inference engines, prefill, decode and batching
minutes: 50
---

## In plain words

Think of a danfo bus. A trip from Ojota to CMS costs about the same fuel with one passenger or with fourteen, so a good driver fills the seats. A smart driver also picks up a new passenger as soon as one gets off, instead of waiting for the whole bus to empty at the last stop. Each passenger's ride gets only a little slower, and the bus carries many more people a day. The one thing to remember: serve many requests at each step, and fill an empty seat at once.

## Concept

Generating a reply has two phases with very different costs.

- **Prefill** reads the whole prompt in one pass and fills the KV cache. All prompt tokens are processed in parallel, so this phase is limited by the GPU's **compute** (how many multiply-adds per second). It decides most of the time to first token.
- **Decode** produces the reply one token at a time. Each step must read every weight of the model from GPU memory, plus the KV cache of the sequence, to produce one token. The arithmetic is small; moving the bytes is what takes time. Decode is limited by **memory bandwidth** (bytes per second).

That second fact is the key to serving. Reading 16 GB of weights at 2,000 GB/s takes 8 milliseconds, whether you produce one token or one token for each of 100 sequences. So the engine **batches**: at each decode step it produces the next token for every sequence it is serving. Throughput rises almost in proportion to the batch size, while each sequence's own speed falls only a little, until the KV cache reads start to dominate or memory runs out.

An **inference engine** is the software that does all this: batching, KV cache management, scheduling, and an API. vLLM, SGLang and Hugging Face's Text Generation Inference are common on data-centre GPUs; llama.cpp and Ollama are common on laptops, CPUs and small machines. Most offer an OpenAI-compatible HTTP API, so the rest of your service does not need to know which engine is behind it.

## Deep dive

**Continuous batching.** Replies have very different lengths. If a batch had to wait for its longest reply before new requests could join (static batching), most slots would sit empty most of the time. Engines instead let a new request take a slot as soon as one finishes, at every step: continuous batching. Exercise 2 shows how much this changes utilisation and waiting time.

**Prefill interrupts decode.** When a new request arrives, its prefill competes with the decode steps of everyone already being served. A long prompt can stall all other streams for a moment. **Chunked prefill** splits long prompts into pieces and mixes them with decode steps, which keeps time per output token steady for existing users at a small cost in time to first token for the new one.

**Prefix caching.** Many requests start with the same tokens: the system prompt, tool definitions, a shared document. Engines can keep the KV cache for a common prefix and reuse it, skipping that part of prefill. This is the self-hosted version of provider prompt caching from Module 6.2, and the same rule applies: put the stable part first.

**The numbers to watch.** Time to first token (TTFT), time per output token (TPOT, or inter-token latency), end-to-end time, and throughput in tokens per second for the whole GPU. Raising the maximum batch size raises throughput and TPOT together. You choose the point where TPOT still meets your target, often around 20 to 50 milliseconds (20 to 50 tokens per second for each user, faster than people read).

**A first-order model.** Time per decode step ≈ (weight bytes + batch × context × KV bytes per token) ÷ memory bandwidth, plus a little overhead. Prefill time ≈ 2 × parameters × prompt tokens ÷ effective FLOPS. These are rough (real engines overlap work and real GPUs do not reach their peak), but good enough to compare options and to plan a load test. The project uses exactly this model.

**Speculative decoding.** A small draft model proposes several tokens; the large model checks them all in one step and keeps the ones it agrees with. When the draft is often right, the large model produces several tokens per step and replies come faster. Engines support it, but it helps most at small batch sizes, where the GPU has spare compute.

## Technical example

Decode throughput and per-user speed for an 8B model in 16-bit on a GPU with 2,000 GB/s of bandwidth, at different batch sizes:

```python
weights = 16e9                 # bytes
kv_per_token = 131072          # bytes, 8B model with grouped-query attention
context = 1325                 # average tokens in the KV cache per sequence
bandwidth = 2000e9             # bytes per second
overhead = 0.003               # seconds per step

for batch in (1, 8, 32, 128, 256):
    step = (weights + batch * context * kv_per_token) / bandwidth + overhead
    print(f"batch {batch:3}: step {step * 1000:5.1f} ms, {1 / step:5.1f} tokens/s per user, "
          f"{batch / step:7.0f} tokens/s for the GPU")
```

It prints:

```text
batch   1: step  11.1 ms,  90.2 tokens/s per user,      90 tokens/s for the GPU
batch   8: step  11.7 ms,  85.5 tokens/s per user,     684 tokens/s for the GPU
batch  32: step  13.8 ms,  72.6 tokens/s per user,    2322 tokens/s for the GPU
batch 128: step  22.1 ms,  45.2 tokens/s per user,    5788 tokens/s for the GPU
batch 256: step  33.2 ms,  30.1 tokens/s per user,    7704 tokens/s for the GPU
```

From batch 1 to batch 32 the GPU's throughput rises about 26 times while each user's speed falls by about a fifth. At 256 sequences each user still gets about 30 tokens a second, within a 40 ms per-token target, and the GPU produces 85 times as many tokens as at batch 1.

## Real-life scenario

A company served an internal coding assistant with a simple Python server that called the model one request at a time. With 30 engineers using it, requests queued and waited half a minute at busy times, and the team asked for four more GPUs. An engineer replaced the server with vLLM on the same single GPU. Continuous batching served all 30 users at once at about 35 tokens a second each, and the request for more GPUs was withdrawn.

**What if** they had bought the four GPUs and kept the old server? They would have had five GPUs each serving one request at a time, at five times the cost, still slower at peak than one GPU with a batching engine.

## Common mistakes

- Serving with a framework that does not batch, or with static batching.
- Judging speed only at batch size 1, or only by total throughput.
- Ignoring prefill: long prompts make time to first token, and they slow everyone else.
- Raising the maximum batch size until per-user speed falls below the target.
- A system prompt that changes per request, defeating prefix caching.

## Check yourself

1. Why is decode limited by memory bandwidth rather than compute?
2. What does continuous batching change compared with static batching?
3. Raising the batch size from 32 to 256 raises throughput. What does it cost, and how do you decide where to stop?
4. When does chunked prefill help, and who pays for it?
