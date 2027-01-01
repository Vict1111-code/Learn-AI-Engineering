# Worked examples: Pretraining and scaling

## Example 1. A budget in one line

1 billion parameters, 20 billion tokens: `6 × 10⁹ × 2 × 10¹⁰ = 1.2 × 10²⁰` FLOPs. At 989 teraFLOPS and 40% utilization: `1.2 × 10²⁰ / (989 × 10¹² × 0.4) / 3600 ≈ 84` GPU-hours.

**Scenario.** *What if the utilization is 20%?* Twice the hours. In a plan, the utilization is often the most uncertain number.

## Example 2. Read the footnote

| Data sheet says | What it means for training |
|---|---|
| 1,979 teraFLOPS bf16, marked "with sparsity" | about 989 for normal dense training |
| 80 GB memory | about 5 billion parameters with AdamW, before activations |

## Example 3. Which curve?

Four small runs: 5.24, 4.82, 4.59, 4.52. A straight line in log-log predicts 4.25 for the next size. The real value was 4.43.

**Scenario.** *Why was the line wrong?* All runs had the same 1.2 million tokens, so the loss approaches a floor that comes from the data. A line cannot bend.

## Example 4. Size or data?

| Change | Loss before | Loss after |
|---|---|---|
| 3.5 times the parameters, same data | 4.59 | 4.43 |
| twice the data, same model | 4.59 | 4.20 |

**Scenario.** *What do you buy next: a larger model, or more text?* At this scale, more text, clearly. At another scale the answer can be the opposite. Measure it.

## Example 5. Copies

A press release appears on 100 of 1,000 pages. **Scenario.** *Do you remove all copies?* Keep one. The content may be useful, once. A thousand copies teach the model to repeat it word for word.

## Example 6. Total or active?

8 experts with 5.6 billion each, 2 per token, 1.6 billion shared: 46.4 billion total and 12.8 billion active.

**Scenario.** *How much memory to use it in bf16?* For all 46.4 billion: about 93 GB. Not 26.

## Example 7. Example 1, in code

The budget in one line, and what a lower utilization does to it.

```python
n, tokens = 1e9, 20e9
flops = 6 * n * tokens
peak = 989e12                     # H100, dense bf16, in FLOPs per second
print(f"work: {flops:.1e} FLOPs")
for utilization in (0.4, 0.2):
    hours = flops / (peak * utilization) / 3600
    print(f"at {utilization:.0%}: {hours:.0f} GPU-hours, {hours / 8 / 24:.2f} days on 8 GPUs")
```

It prints:

```text
work: 1.2e+20 FLOPs
at 40%: 84 GPU-hours, 0.44 days on 8 GPUs
at 20%: 169 GPU-hours, 0.88 days on 8 GPUs
```

**Scenario.** 84 GPU-hours fit in half a day on one machine with 8 GPUs. *What if* you can only reach 20%, because your data loader is slow or the GPUs wait on each other? The same run takes twice as long and costs twice as much. E08 turns this into a plan sheet, and lesson 3 explains why the right answer is to measure utilization on a short run first.

## Example 8. One budget, five ways to spend it

The same 1.2 × 10²⁰ FLOPs, split between model size and tokens in five ways. The loss comes from the curve published with the Chinchilla paper, the same constants as in E02.

```python
E, A, B, alpha, beta = 1.6934, 406.4, 410.7, 0.3392, 0.2849   # published with the Chinchilla paper
budget = 1.2e20
for n in (1e8, 3e8, 1e9, 3e9, 1e10):
    tokens = budget / (6 * n)
    loss = E + A / n ** alpha + B / tokens ** beta
    print(f"{n:8.0e} parameters, {tokens:8.1e} tokens ({tokens / n:7.1f} per parameter): loss {loss:.3f}")
```

It prints:

```text
   1e+08 parameters,  2.0e+11 tokens ( 2000.0 per parameter): loss 2.727
   3e+08 parameters,  6.7e+10 tokens (  222.2 per parameter): loss 2.573
   1e+09 parameters,  2.0e+10 tokens (   20.0 per parameter): loss 2.531
   3e+09 parameters,  6.7e+09 tokens (    2.2 per parameter): loss 2.594
   1e+10 parameters,  2.0e+09 tokens (    0.2 per parameter): loss 2.778
```

**Scenario.** The best of the five is 1 billion parameters on 20 billion tokens, 20 tokens per parameter. Ten times smaller reads too much for its size; ten times larger barely reads anything. The curve is flat near the best point, so being off by a factor of three costs little; being off by ten costs a lot. *What if* you plan to serve the model to millions of users? Then a smaller model trained on more tokens can be worth its higher loss, because every answer is cheaper. That is why many open models are trained far beyond 20 tokens per parameter.

## Example 9. Two experts for each token

A router gives 4 tokens a score for each of 4 experts. Each token goes to its best two.

```python
import numpy as np

scores = np.array([[2.0, 1.0, 0.1, 0.0],       # router scores: 4 tokens, 4 experts
                   [1.8, 0.2, 1.5, 0.1],
                   [2.2, 0.3, 0.2, 1.9],
                   [0.1, 0.0, 0.3, 0.2]])
k = 2
chosen = np.argsort(-scores, axis=1, kind="stable")[:, :k]
print("chosen experts per token:", chosen.tolist())
load = [0, 0, 0, 0]
for e in chosen.flatten().tolist():
    load[e] += 1
print("choices per expert:", load)
top = np.take_along_axis(scores, chosen, axis=1)
w = np.exp(top - top.max(axis=1, keepdims=True))
print("weights of token 0:", (w / w.sum(axis=1, keepdims=True))[0].round(3).tolist())
```

It prints:

```text
chosen experts per token: [[0, 1], [0, 2], [0, 3], [2, 3]]
choices per expert: [3, 1, 2, 2]
weights of token 0: [0.731, 0.269]
```

**Scenario.** Expert 0 gets 3 of 8 choices, expert 1 only one. With thousands of tokens, a favourite like expert 0 would be overloaded and expert 1 would learn nothing. *What if* you add the balance loss of E04 to training? It rewards the router for spreading the choices, and `load` moves towards 2, 2, 2, 2. The weights of token 0, 0.731 and 0.269, are a softmax over its two chosen scores only.

## Example 10. Near copies

Two versions of the same press release, with one word changed, and an unrelated news item. Words are cut into runs of three, the shingles of E03.

```python
def shingles(text, n=3):
    w = text.lower().split()
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


release = ("The Governor will commission the new Ikeja bus terminal on {day} at 10 am . The terminal has "
           "space for 120 buses , a clinic , shops and a covered waiting hall for 2,000 passengers . "
           "Residents are advised to use the Agege road during the ceremony .")
a, b = release.format(day="Monday"), release.format(day="Tuesday")
c = "Heavy rain is expected in Lagos on Monday and drivers should avoid the Third Mainland Bridge ."
for name, other in (("a and b", b), ("a and c", c)):
    x, y = shingles(a), shingles(other)
    print(f"{name}: {len(x & y)} shared of {len(x | y)}, Jaccard {len(x & y) / len(x | y):.2f}")
```

It prints:

```text
a and b: 43 shared of 49, Jaccard 0.88
a and c: 0 shared of 61, Jaccard 0.00
```

**Scenario.** One changed word breaks only the few shingles that contain it, so the two releases still share 88% of them. An exact hash would call them different documents. *What if* the text is very short? Then one change breaks a large share of its shingles, and near copies slip through. That is one reason why real pipelines also filter out very short documents, as `looks_like_prose` in E03 does.
