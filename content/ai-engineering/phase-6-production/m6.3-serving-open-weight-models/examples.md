# Worked examples: Serving open-weight models

## Example 1. Memory for one 80 GB GPU

| Model | Precision | Weights | KV cache per 4,000-token conversation | Conversations that fit |
|---|---|---|---|---|
| 8B | bf16 | 16 GB | 0.52 GB | 106 |
| 8B | int4 | 4 GB | 0.52 GB | 129 |
| 70B | bf16 | 141 GB | 1.31 GB | does not fit |
| 70B | int4 | 35 GB | 1.31 GB | 27 |

**Scenario.** *Someone proposes the 70B model "because it fits in 4-bit".* It fits 27 long conversations per GPU. Check whether that covers your peak before you compare quality.

## Example 2. Time per token against batch size

```python
weights, kv, ctx, bw = 16e9, 131072, 1325, 2000e9
for batch in (16, 64, 128, 256, 294):
    step = (weights + batch * ctx * kv) / bw + 0.003
    print(f"batch {batch:3}: {step * 1000:4.1f} ms per token, {batch / step:6.0f} tokens/s for the GPU, "
          f"{'meets' if step <= 0.04 else 'misses'} a 40 ms target")
```

It prints:

```text
batch  16: 12.4 ms per token,   1291 tokens/s for the GPU, meets a 40 ms target
batch  64: 16.6 ms per token,   3865 tokens/s for the GPU, meets a 40 ms target
batch 128: 22.1 ms per token,   5788 tokens/s for the GPU, meets a 40 ms target
batch 256: 33.2 ms per token,   7704 tokens/s for the GPU, meets a 40 ms target
batch 294: 36.5 ms per token,   8048 tokens/s for the GPU, meets a 40 ms target
```

**Scenario.** *The team wants the largest batch memory allows.* Here memory allows 294 and the 40 ms target still holds, so the largest batch is fine. With longer contexts, the target would bite first.

## Example 3. API or own GPUs

| Average traffic | API a month | Three GPUs a month | Cheaper |
|---|---|---|---|
| 1 req/s | $3,469 | $5,475 | API |
| 2 req/s | $6,938 | $5,475 | Own GPUs |
| 4 req/s | $13,876 | $5,475 | Own GPUs |

**Scenario.** *Traffic is 4 requests a second on average but almost nothing at night.* The GPUs still cost $5,475; the API cost falls with the night. Check hourly traffic, and consider scaling down at night or overflowing to the API at peaks.

## Example 4. A quantized model's report card

| Slice | bf16 | int4 | Change |
|---|---|---|---|
| Overall | 83.0 | 82.2 | -0.8 |
| English refunds | 85.1 | 84.6 | -0.5 |
| Spanish (all) | 80.4 | 74.3 | -6.1 |
| Must-pass (29 cases) | 29 / 29 | 28 / 29 | one lost |

**Scenario.** *"It's under a point worse, ship it."* Not with a lost must-pass case and a six-point drop for Spanish speakers. Keep bf16 or 8-bit for those, or try another 4-bit method, and measure again.
