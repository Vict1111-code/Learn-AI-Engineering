---
id: c04
title: "Mixture of experts: more knowledge for the same work"
minutes: 50
---

## In plain words

A big hospital has many specialists, but a patient does not see all of them. A nurse at the front desk sends each patient to the two doctors who fit best. The hospital knows a great deal, yet each visit costs only two doctors' time. A mixture of experts is that hospital: many expert parts, a small router at the desk, and only a few experts at work for each token. The trouble comes when the nurse sends everybody to the same favourite doctor. Remember this: an MoE stores a lot but uses only a little per token, as long as the work is shared out.

## Concept

In a normal model, every token passes through every parameter. A **mixture of experts** (MoE) breaks this rule in the feed-forward part. Instead of one, each block has many, the experts, and a small router chooses a few of them for each token. The model can store much more, because it has many experts. It is not slower, because each token uses only a few.

## Deep dive

**The router** is a linear layer that gives each expert a score for the current token. The top `k` win, often 1 or 2 of 8, or a few of many dozens. Their outputs are mixed with weights from a softmax over the winning scores. Attention stays shared: every token uses all of it.

**Two numbers instead of one.** An MoE model has a **total** number of parameters, all experts together, and an **active** number, what one token uses. A well-known example has 8 experts in every layer and uses 2 per token. Its authors give 47 billion parameters in total and 13 billion active ones. The work per token is that of a model with 13 billion. The memory is that of 47.

**Why does it help?** Different tokens need different knowledge: code, chemistry, Yoruba, recipes. With experts, these do not all have to share the same weights. For the same training compute, MoE models usually reach a lower loss than dense models.

**The problem: favourites.** At the start, one expert happens to be a little better. The router sends it more tokens. It learns more, and becomes even better. Soon a few experts get everything, and the rest learn nothing. Two tools help:

- A **balance loss**, added with a small factor: it is 1.0 when all experts get the same share, and grows when the router prefers some.
- A **capacity**: each expert takes at most a fixed number of tokens per batch. What does not fit is dropped and passes through the block unchanged, through the residual. A dropped token is lost work, so the number must be watched.

**The price:**

- **Memory.** All experts must be in memory, even if each token uses two. For use, this is the size of the total.
- **Communication.** On many GPUs, the experts are spread out, and tokens travel between the GPUs. This can cost more than the calculation.
- **Training is harder.** Unstable routers, and fine-tuning that can disturb the balance.

**Where you meet it.** Many of the largest models today are said to be MoE models. Every model card with "total" and "active" parameters is one. When you plan memory for them, use the total. When you plan speed, the active part is a first guess.

## Technical example

A router with 8 experts and 2 choices per token, a capacity of 1.25 times the fair share. First even, then with a favourite, then with two.

```python
import numpy as np

rng = np.random.default_rng(0)
tokens, d, experts, k = 4096, 16, 8, 2
x = rng.normal(size=(tokens, d))

def report(name, router, bias=0.0):
    scores = x @ router + bias
    chosen = np.argsort(-scores, axis=1)[:, :k]
    f = np.bincount(chosen.ravel(), minlength=experts) / chosen.size
    p = np.exp(scores - scores.max(1, keepdims=True))
    p = (p / p.sum(1, keepdims=True)).mean(0)
    capacity = int(np.ceil(1.25 * tokens * k / experts))
    dropped = np.maximum(np.bincount(chosen.ravel(), minlength=experts) - capacity, 0).sum() / chosen.size
    print(f"{name:<10} share per expert {np.round(f, 2)}  balance loss {experts * (f * p).sum():.2f}  dropped {dropped:.0%}")

router = rng.normal(size=(d, experts)) * 0.1
report("even", router)
report("favourite", router, np.array([1.0, 0, 0, 0, 0, 0, 0, 0]))      # expert 0 has a head start
report("collapsed", router, np.array([3.0, 3.0, 0, 0, 0, 0, 0, 0]))    # two experts get almost everything

shared, per_expert = 1.6e9, 5.6e9
print(f"8 experts, 2 per token: {(shared + 8 * per_expert) / 1e9:.1f} billion stored, {(shared + 2 * per_expert) / 1e9:.1f} billion used per token")
```

Running it prints:

```text
even       share per expert [0.1  0.12 0.11 0.14 0.15 0.15 0.1  0.12]  balance loss 1.00  dropped 0%
favourite  share per expert [0.47 0.07 0.05 0.09 0.1  0.11 0.05 0.06]  balance loss 1.46  dropped 31%
collapsed  share per expert [0.5 0.5 0.  0.  0.  0.  0.  0. ]  balance loss 3.44  dropped 69%
8 experts, 2 per token: 46.4 billion stored, 12.8 billion used per token
```

With an even router, nothing is dropped. A small head start for expert 0 doubles its share in this batch, and 31% of all choices find no room. When two experts take everything, the balance loss is 3.44, and 69% are dropped. Six experts are in memory, and do nothing. The last line is the arithmetic of the example from the deep dive.

## Real-life scenario

A team serves an open MoE model with 47 billion parameters in total and 13 billion active ones. They plan memory for 13 billion, since "that's what the model uses". The model does not fit on their GPU. What if they had read the model card to the end? Each token uses only two experts, but the next token can use two others, so all of them have to be ready. They need the memory for 47 billion, about 94 GB in bf16, or a version with fewer bits per weight.

## Common mistakes

- Planning memory with the active parameters.
- Training without a balance loss, and not watching the shares of the experts.
- Ignoring dropped tokens.
- Comparing an MoE and a dense model only by the total number of parameters.
- Believing every expert has a clear topic. Often their specialties are hard to name.

## Check yourself

1. 64 experts, 6 per token, each with 100 million parameters, plus 2 billion shared. Total and active?
2. Why does the router tend to produce favourites?
3. What happens to a token that is dropped because its expert is full?
4. What if you set the capacity factor to 10? What do you win, and what do you lose?
