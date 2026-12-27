# Worked examples: Hugging Face and open-weight models

## Example 1. Size and memory from config.json

SmolLM2-135M: width 576, 30 layers, 9 query heads, 3 key-value heads, feed-forward 1536, vocabulary 49,152, tied tables.

```python
d, L, h, kv, f, V = 576, 30, 9, 3, 1536, 49152
hd = d // h
layer = d * h * hd + 2 * d * kv * hd + h * hd * d + 3 * d * f + 2 * d
total = L * layer + V * d + d
print(f"{total:,} parameters, {total * 2 / 1e9:.2f} GB in bf16, {2 * L * kv * hd * 2:,} bytes of cache per token")
```

It prints:

```text
134,515,008 parameters, 0.27 GB in bf16, 23,040 bytes of cache per token
```

**Scenario.** *Will it fit on a phone with 1 GB free for the model?* The weights take 0.27 GB. A conversation of 4,000 tokens adds about 0.09 GB of cache. Yes, with room to spare.

## Example 2. A first licence answer

| Licence in the header | Commercial product? |
|---|---|
| apache-2.0, mit | yes, keep the notice |
| cc-by-nc-4.0 | no |
| other, or a family's own licence | read the terms |
| missing | ask the authors |

**Scenario.** *A fine-tune says apache-2.0, its base model has a non-commercial licence.* Do not use it until someone who knows the law has looked: the base model's terms may still apply.

## Example 3. What generate really does

| Call | SmolLM2-135M-Instruct | Qwen2.5-0.5B-Instruct |
|---|---|---|
| no settings | greedy | samples (from its generation_config) |
| `do_sample=False` | greedy | greedy, repetition penalty 1.1 still on |
| all settings written out | what you wrote | what you wrote |

**Scenario.** *The same test gives different answers on each run, only for one model.* Print `model.generation_config`. That model samples by default.

## Example 4. Is the difference real?

Two models, 10 questions, right on 1 and on 5. They disagree on 6 questions: 1 for A, 5 for B.

```python
import math
n, k = 6, 1
p = 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
print(f"p = {p:.2f}")
```

It prints:

```text
p = 0.22
```

**Scenario.** *Your lead wants to switch to B tomorrow.* The data do not show that B is better, only that it might be. Write 100 more questions, then decide.

## Example 5. Choosing between two models

| | Smaller model | Larger model |
|---|---|---|
| right answers (10 questions) | 1 to 3 | 5 |
| tokens per second on 2 CPU cores | 21.5 | 7.9 |
| weights in bf16 | 0.27 GB | 0.99 GB |
| Yoruba sentence | 28 tokens | 19 tokens |

**Scenario.** *An offline helper for Yoruba-speaking farmers on cheap phones.* Neither result settles it. Test both on 100 real Yoruba questions, measure on the target phone, and choose the smallest model that is right often enough.
