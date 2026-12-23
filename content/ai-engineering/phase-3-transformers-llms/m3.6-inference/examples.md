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
