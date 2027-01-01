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

## Example 5. One outlier and the int8 round trip

Exercise 5 in numpy. A 512 × 512 layer with one large weight, as real models have, quantized to `int8` with one scale for the whole matrix, and with a scale per row.

```python
import numpy as np

rng = np.random.default_rng(0)
w = rng.normal(0, 0.02, size=(512, 512)).astype(np.float32)
w[7, 300] = 1.5                              # one outlier weight, as real models have
x = rng.normal(size=512).astype(np.float32)


def int8_round_trip(w, per_row):
    peak = np.abs(w).max(axis=1, keepdims=True) if per_row else np.abs(w).max()
    scale = peak / 127
    q = np.clip(np.round(w / scale), -127, 127).astype(np.int8)
    return q, q.astype(np.float32) * scale


for per_row in (False, True):
    q, back = int8_round_trip(w, per_row)
    err = np.linalg.norm(w @ x - back @ x) / np.linalg.norm(w @ x)
    zeros = np.mean(q == 0)
    label = "a scale per row" if per_row else "one scale     "
    print(f"{label}: {q.nbytes:,} bytes (plus scales) instead of {w.nbytes:,}, "
          f"weights that became 0: {zeros:.0%}, output error {err:.2%}")
```

It prints:

```text
one scale     : 262,144 bytes (plus scales) instead of 1,048,576, weights that became 0: 23%, output error 15.83%
a scale per row: 262,144 bytes (plus scales) instead of 1,048,576, weights that became 0: 1%, output error 0.69%
```

**Scenario.** *A teammate reports that the 8-bit model "got much worse".* Check how it was quantized before you blame 8 bits: with one scale, the outlier sets the step size and almost a quarter of all weights become 0. With a scale per row the same 8 bits give an output error under 1%.

*What if* the outlier were in the input activations instead of the weights? Weight scales cannot help then. That is the problem that LLM.int8() and AWQ address, by keeping a few outlier features in 16-bit or by scaling the weights that meet them.

## Example 6. Replicas for the peak, and the rest of the day

Lesson 5 and exercise 6 in one sum. Kora's weekday traffic (synthetic), with each replica serving 1.5 requests a second within the latency target and 30% headroom.

```python
import math

# requests per second in each hour of a weekday at Kora (synthetic)
hourly = [0.2, 0.1, 0.1, 0.1, 0.2, 0.4, 1.0, 2.2, 3.6, 4.1, 4.0, 3.8,
          3.5, 3.9, 4.2, 3.7, 3.0, 2.4, 1.8, 1.5, 1.2, 0.9, 0.6, 0.3]
per_replica = 1.5                            # requests per second one replica serves within the SLO
headroom = 1.3

fixed = math.ceil(max(hourly) * headroom / per_replica)
scaled = [max(1, math.ceil(r * headroom / per_replica)) for r in hourly]
print("replicas for the peak, all day:", fixed, "->", fixed * 24, "GPU-hours")
print("replicas hour by hour:", scaled)
print("GPU-hours when scaling:", sum(scaled))
print(f"average use of the fixed fleet: {sum(hourly) / (fixed * per_replica * 24):.0%}")
```

It prints:

```text
replicas for the peak, all day: 4 -> 96 GPU-hours
replicas hour by hour: [1, 1, 1, 1, 1, 1, 1, 2, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 2, 2, 2, 1, 1, 1]
GPU-hours when scaling: 56
average use of the fixed fleet: 32%
```

**Scenario.** *The CTO asks why the GPU bill is so high for a fleet that "is never busy".* Sized for the afternoon peak all day, it is used 32% of the time. Scaling hour by hour cuts 96 GPU-hours to 56, if cold starts are planned for (exercise 6).

*What if* new replicas take 10 minutes to start and traffic doubles from 7 am to 8 am? Scale on the clock as well as on load: start the morning replicas at 6:45, before the queue tells you.

## Example 7. Why grouped-query attention matters for serving

Lesson 2's formula with three attention designs, for a model shaped like an 8B model, 8,000-token conversations and 60 GB free after the weights.

```python
layers, heads, head_dim, context, free_gb = 32, 32, 128, 8000, 60


def kv_gb(kv_heads):
    per_token = 2 * layers * kv_heads * head_dim * 2           # key and value, 16-bit
    return per_token * context / 1e9


for name, kv_heads in (("full attention, 32 KV heads", 32), ("grouped-query, 8 KV heads", 8),
                       ("multi-query, 1 KV head", 1)):
    per_seq = kv_gb(kv_heads)
    print(f"{name:28}: {per_seq:5.2f} GB per 8,000-token conversation, {int(free_gb // per_seq):4} fit in {free_gb} GB")
```

It prints:

```text
full attention, 32 KV heads :  4.19 GB per 8,000-token conversation,   14 fit in 60 GB
grouped-query, 8 KV heads   :  1.05 GB per 8,000-token conversation,   57 fit in 60 GB
multi-query, 1 KV head      :  0.13 GB per 8,000-token conversation,  457 fit in 60 GB
```

**Scenario.** *Two open models score the same on your eval set, but one has full multi-head attention.* It fits a quarter as many conversations on the same GPU. For serving, the number of KV heads matters as much as the parameter count.

*What if* you quantize the KV cache to 8 bits, as engines such as vLLM allow? Every line halves again, and twice as many conversations fit. Check quality on long conversations, where small errors in the cache add up.
