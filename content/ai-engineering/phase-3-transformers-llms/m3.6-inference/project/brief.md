# Project: Make Your GPT Fast, and Prove It Is Still Your GPT

## The real problem
Your team wants to put a model behind an API. The first prototype takes many seconds for a short answer, and nobody can say how many users one machine can serve. You are asked to make generation fast with a KV cache, to prove that the model still writes exactly what it wrote before, to measure speed honestly, and to recommend sampler settings and limits that the team can defend.

## What you build
A **public** repository `fast-gpt`, or a folder `m3.6-inference/` in your solutions repo.

### Part A: the cache
1. Add a KV cache to **your** GPT from Module 3.3, as in E03, in your own code.
2. **Proof:** for 100 prompts from the validation part of WikiText-2, the logits of every step with the cache equal those without, up to 1e-5. Also when the prompt is fed in pieces of different sizes.
3. Greedy generation of 100 tokens gives identical tokens for all 100 prompts. Sampling with the same seed too.
4. The context limit is enforced: what happens when the conversation reaches it? Decide (refuse, or drop the oldest tokens and fill the cache again), implement it, and test it.

### Part B: how fast?
On your own computer, with at least 5 repetitions per point, reporting the median and the spread:
1. Your M3.3 model, and a larger one with random weights (`d` = 512, 8 layers, 8 heads, context 1,024), generating 64, 256 and 448 new tokens after a prompt of 64, with and without the cache.
2. The time of the prefill for prompts of 64, 256 and 1,024 tokens, and the time of one decode step at positions 64, 256 and 1,023.
3. Charts: total time against new tokens, and time per decode step against position.
4. **Bar:** identical tokens, and at least **5 times faster** with the cache for the larger model with 448 new tokens.

Mine, on two CPU cores, best of three runs:

| Model | Without cache | With cache | Faster |
|---|---|---|---|
| Module 3.3, 16 + 112 tokens | 0.56 s | 0.20 s | 2.8 times |
| 27 million parameters, 64 + 448 tokens | 62.9 s | 5.1 s | 12.3 times |

The prefill of 1,024 tokens took 470 ms, about 0.46 ms per token. One decode step at position 1,023 took 20.7 ms.

### Part C: many users
1. Measure one decode step for batches of 1, 2, 4, 8, 16, 32 and 64, at position 256, and report tokens per second for the server and milliseconds per token for each user.
2. Repeat the whole measurement at another time, and report how much it varies. Mine varied by up to 50% between runs.
3. Choose the largest batch that keeps every user below 50 ms per token on your computer.
4. Simulate 200 requests arriving at random times, with prompt and answer lengths of your choice, served with your cache and batches of your chosen size. Report the time to first token and the time per output token as p50 and p95, and the throughput. Use your code from E04.

### Part D: the sampler
1. Your three samplers from E01, in PyTorch, inside your generation loop.
2. On your trained GPT, with 300 validation prompts and 48 new tokens: repeated 4-token pieces, the share of tokens the model gave less than 1%, and the mean log-probability, for at least six settings. Fix the seed.
3. Choose and justify a setting for two products: an autocomplete, and a story generator.

### Part E: the memory plan
For Llama 3 8B (32 layers, 8 key-value heads of 128 numbers) in bf16 on an 80 GB GPU: the cache per token, how many requests fit with a reserved context of 2,048, 8,192 and 32,768, and how many fit if the cache grows in blocks and requests have the lengths of your simulation. Then the same for your own GPT on your own computer.

### Part F: the report
`REPORT.md`, at most two pages, for the team: what the cache does and how you proved it is correct, your speed numbers with their spread, the batch size and context limit you recommend and why, your sampler settings, and three things you would measure next on a real GPU.

### Tests
At least 12 meaningful pytest tests, including the proofs of Part A, the samplers on hand-made distributions, the context limit, and the memory formulas.

## Out of scope
Real GPUs, quantization, speculative decoding (you may try it as an extra), and serving over HTTP (Phase 6).

## Hints
- Put `torch.no_grad()` around generation, and `model.eval()` before it.
- `torch.set_num_threads` and closing other programs make your timings less noisy. Run one measurement at a time.
- Compare logits, not only tokens: two different logits can still give the same greedy token for a while.
- If your cache is not faster for short texts, that is normal. Measure longer ones.
