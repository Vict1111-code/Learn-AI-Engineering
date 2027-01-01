# Worked examples: Inference

## Example 1. Is the cache right?

| Test | What a failure points to |
|---|---|
| logits of each step equal those without the cache | positions or mask |
| a prompt in pieces of 7, 1 and 4 tokens equals one piece | a mask that only works for one new token |
| greedy tokens are the same for 30 steps | small errors that add up |
| the cache before a step is unchanged after it | the cache is changed in place |

## Example 2. Cache memory in one line

40 layers, 8 key-value heads of 128 numbers, bf16, 4,000 tokens:

```python
print(f"{2 * 40 * 8 * 128 * 4000 * 2 / 2 ** 30:.2f} GiB")
```

It prints:

```text
0.61 GiB
```

**Scenario.** *How many such conversations fit into 20 GiB?* 32, and fewer if the weights share that memory.

## Example 3. Choosing a sampler

| Product | Setting | Why |
|---|---|---|
| fill in a form, answer with a number | greedy | the same input must give the same answer |
| autocomplete in an editor | low temperature, top-p | likely, but not always the same |
| a story for children | temperature 0.8, top-p 0.95 | varied, without picks from the unlikely tail |

**Scenario.** *A user says the answers change every time.* That is sampling. If the product needs the same answer, use greedy, or a fixed seed where the API offers one.

## Example 4. Two kinds of slow

| What users say | Phase | First thing to try |
|---|---|---|
| "the first word takes ages" | prefill | a shorter prompt, a cached system prompt |
| "the text appears slowly" | decode | a smaller or quantized model, speculative decoding |
| "it is fast at night and slow at noon" | the queue | more GPUs, or a smaller maximum context |

## Example 5. Mean or percentile?

99 requests wait 0.1 s, one waits 30 s. The mean is 0.4 s, the p95 is 0.1 s, and the p99.5 is above 10 s. **Scenario.** *Which number goes on the dashboard?* The p50 and the p95, and an alarm for the maximum. One user in a hundred who waits 30 seconds still writes the review.

## Example 6. Five samplers, one seed

The same six invented scores, 1,000 draws each, and the same seed for every setting, so that only the setting changes.

```python
import numpy as np

words = ["rice", "beans", "yam", "bread", "plantain", "snails"]
logits = np.array([2.0, 1.6, 1.2, 0.5, 0.2, -1.5])     # invented scores after "For lunch I want"


def pick(logits, rng, t=1.0, k=None, p=None):
    if t == 0:
        return int(np.argmax(logits))
    z = logits / t
    if k is not None:
        z = np.where(z >= np.sort(z)[-k], z, -np.inf)
    probs = np.exp(z - z.max())
    probs /= probs.sum()
    if p is not None:
        order = np.argsort(-probs)
        keep = order[: int(np.searchsorted(np.cumsum(probs[order]), p)) + 1]
        probs = np.where(np.isin(np.arange(len(probs)), keep), probs, 0.0)
        probs /= probs.sum()
    return min(int(np.searchsorted(np.cumsum(probs), rng.random())), len(probs) - 1)


for name, settings in [("greedy", dict(t=0)), ("t=1.0", {}), ("t=1.5", dict(t=1.5)),
                       ("top-k 2", dict(k=2)), ("top-p 0.8", dict(p=0.8))]:
    rng = np.random.default_rng(7)                      # the same seed for every setting
    counts = [0] * len(words)
    for _ in range(1000):
        counts[pick(logits, rng, **settings)] += 1
    print(f"{name:10}", " ".join(f"{w}:{c}" for w, c in zip(words, counts) if c))
```

It prints:

```text
greedy     rice:1000
t=1.0      rice:401 beans:263 yam:184 bread:80 plantain:60 snails:12
t=1.5      rice:333 beans:235 yam:188 bread:119 plantain:100 snails:25
top-k 2    rice:603 beans:397
top-p 0.8  rice:485 beans:308 yam:207
```

Greedy never varies. A higher temperature flattens the curve and even "snails" gets picked 25 times. Top-k 2 cuts to two words, whatever the scores. Top-p 0.8 keeps as many words as it takes to reach 80 % of the probability: three here, but it would keep more on a flatter curve. That is the difference between the two cuts.

**Scenario.** A menu assistant for a canteen sometimes suggests odd dishes. *What if* you lower the temperature to 0.7 and add top-p 0.9? The rare picks from the tail disappear, and the common dishes still vary a little.

## Example 7. Reading the weights is the bottleneck

The back-of-the-envelope model of E06 for one invented GPU and a 7B model.

```python
params, bytes_per_param = 7e9, 2            # a 7B model in bf16
flops, bandwidth, mfu = 300e12, 2e12, 0.5   # an invented GPU with round numbers

prefill = 2 * params * 1000 / (flops * mfu)         # a prompt of 1,000 tokens
for batch in [1, 8, 64, 256]:
    read = params * bytes_per_param / bandwidth     # every step reads all weights once
    math_ = 2 * params * batch / (flops * mfu)      # and does 2 FLOPs per weight per sequence
    step = max(read, math_)
    print(f"batch {batch:3}: step {step * 1000:5.1f} ms, {batch / step:6.0f} tokens/s in all, "
          f"{'memory' if read > math_ else 'compute'}-bound")
print(f"prefill of 1,000 tokens: {prefill * 1000:.0f} ms")
```

It prints:

```text
batch   1: step   7.0 ms,    143 tokens/s in all, memory-bound
batch   8: step   7.0 ms,   1143 tokens/s in all, memory-bound
batch  64: step   7.0 ms,   9143 tokens/s in all, memory-bound
batch 256: step  23.9 ms,  10714 tokens/s in all, compute-bound
prefill of 1,000 tokens: 93 ms
```

From 1 to 64 users, a step takes the same 7 ms, because it is spent reading the weights, not calculating. So 64 users get 64 times the tokens for free. Only at a few hundred does arithmetic take over. The prompt of 1,000 tokens takes 93 ms, about 13 decode steps: reading a prompt is cheap per token, writing is expensive.

**Scenario.** *Finance asks whether one more GPU doubles the users you can serve.* With batch 8, you have not used this GPU yet: raise the batch first. *What if* the replies are long and the context is large? Then the KV cache, not the arithmetic, limits the batch, as in E05.

## Example 8. Waiting for the longest reply

Twelve requests and four slots, simulated as in E08.

```python
lengths = [5, 400, 20, 8, 300, 12, 6, 50, 9, 200, 15, 7]   # output tokens of 12 requests
slots = 4

start, static = 1, []
for i in range(0, len(lengths), slots):
    batch = lengths[i:i + slots]
    static += [start + n - 1 for n in batch]
    start += max(batch)

free_at, continuous = [1] * slots, []
for n in lengths:
    s = free_at.index(min(free_at))
    continuous.append(free_at[s] + n - 1)
    free_at[s] = continuous[-1] + 1

for name, done in [("static", static), ("continuous", continuous)]:
    print(f"{name:10}: all done at step {max(done)}, a request waits {sum(done) / len(done):.0f} steps "
          f"on average, the 12-token reply at step {done[5]}, {sum(lengths) / max(done):.2f} tokens per step")
```

It prints:

```text
static    : all done at step 900, a request waits 453 steps on average, the 12-token reply at step 412, 1.15 tokens per step
continuous: all done at step 400, a request waits 108 steps on average, the 12-token reply at step 20, 2.58 tokens per step
```

With static batches, the reply of 12 tokens waits behind the reply of 400 tokens of the first batch, and is done at step 412. With continuous batching it is done at step 20. The same GPU finishes everything in less than half the time, because no slot sits idle while others still have work.

**Scenario.** Users complain that short questions sometimes take very long. *What if* the server uses static batches? Then a short question is only as fast as the longest reply in its batch. Switching to continuous batching (vLLM and other engines do it by default) fixes that without new hardware.
