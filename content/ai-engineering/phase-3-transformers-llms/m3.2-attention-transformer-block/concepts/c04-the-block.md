---
id: c04
title: "The transformer block: a stream with two workers"
minutes: 70
---

## In plain words

Think of a kitchen with a long counter, one plate for each guest. Two cooks walk along it. The first looks at all the plates and moves a little from one plate to another where it helps. The second works on each plate alone and adds something to it. Neither cook throws a plate away and starts again: they only add. A model is this pair of cooks repeated many times along the same counter. Remember this: each part adds to the stream, it never replaces it.

## Concept

A transformer is one block, repeated many times. Imagine a stream of numbers that flows from the bottom to the top, one lane for each token. In each block, two workers read from the stream and **add** something to it:

1. **Attention:** the tokens talk to each other. Information moves between the lanes.
2. **Feed-forward:** each token thinks for itself. Nothing moves between the lanes.

Nobody replaces the stream. Everybody only adds. It is called the **residual stream**.

## Deep dive

**The block in two lines:**

`x = x + attention(norm(x))`
`x = x + feed_forward(norm(x))`

**Why "x +"?** You know the idea from the networks for images. The signal and the gradient have a road without obstacles. In the copying task, two layers *without* the residual reached 6 to 10% instead of 100%, and eight layers only 2% (one run). Of all the parts, this one hurt most when I took it out, together with the second layer.

**Normalization** keeps the numbers at one size. **RMSNorm** divides each token by the root of its mean square and multiplies by a learned scale. LayerNorm also subtracts the mean. Both look at one token at a time, so they do not care about the batch, unlike BatchNorm.

**Before or after?** The original Transformer normalized *after* the addition. Most models today do it *before* each worker, so the stream itself is never touched. A well-known paper showed that this version is calmer at the start of training and can do without a long warm-up. Then the stream grows from layer to layer, and one last norm at the very end is needed.

**The feed-forward part** makes the vector wider, applies a non-linear function, and makes it narrow again. The classic version is four times as wide. Many models use a **gate** (SwiGLU): one layer calculates the content, and a second decides how much of it gets through. This costs a third matrix, so the width is reduced to two thirds, and the number of parameters stays the same.

**Count the parameters.** Attention has `4d²`, and feed-forward `3 × d × (8/3)d = 8d²`. Together about **12d²** per block. So two thirds of a transformer are in the part that nobody talks about. A model with `d = 768` and 12 blocks has about 85 million, plus the embeddings. Learn this rule: you will need it in Module 3.4.

**What does each part give?** My table for the copying task: two layers, `d = 64`, 600 steps, three runs.

| Version | Result with 20 symbols |
|---|---|
| complete | 100% |
| one layer | 0 to 1% |
| without residual | 6 to 10% |
| without positions | 49 to 51% |
| without normalization | 100%, a little later |
| normalization after instead of before | 100%, a little later |
| without feed-forward | 100% |
| without dividing by the root of d | 100% |
| one head instead of four | 100% |

Be careful with the lower half. It does **not** say that these parts are useless. It says that a small model with an easy task does not need them. Copying is pure attention, so of course the feed-forward part is not missed. Eight layers without normalization worked as well. The benefit of the calm parts appears with depth, size and long training. An experiment answers only the question that it asks.

## Technical example

How much gradient reaches the first of 24 layers? (Only feed-forward layers, at the start of training.)

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
from torch import nn

def stack(kind, layers=24, d=64):
    """Gradient that reaches the input of each layer, compared with the last one. Small feed-forward layers only."""
    torch.manual_seed(0)
    parts = [nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d)) for _ in range(layers)]
    norms = [nn.RMSNorm(d) for _ in range(layers)]
    x = torch.randn(32, d, requires_grad=True)
    seen, h = [], x
    for f, n in zip(parts, norms):
        h.retain_grad()
        seen.append(h)
        if kind == "nothing":
            h = f(h)
        elif kind == "norm, no residual":
            h = f(n(h))
        elif kind == "residual, norm after":
            h = n(h + f(h))
        else:                                              # "residual, norm before"
            h = h + f(n(h))
    (h * torch.randn_like(h)).sum().backward()
    return seen[0].grad.norm().item() / seen[-1].grad.norm().item()

for kind in ("nothing", "norm, no residual", "residual, norm after", "residual, norm before"):
    print(f"{kind:<22} gradient at layer 1 / layer 24: {stack(kind):.1e}")
```

Running it prints something close to this:

```
nothing                gradient at layer 1 / layer 24: 2.0e-18
norm, no residual      gradient at layer 1 / layer 24: 8.9e-01
residual, norm after   gradient at layer 1 / layer 24: 1.0e+00
residual, norm before  gradient at layer 1 / layer 24: 1.4e+00
```

With nothing, the first layer gets a gradient that is about 18 powers of ten too small. It will never learn. The norm alone already repairs the *size* of the gradient here. And yet the model without a residual failed in the table above. A gradient of the right size is necessary, but it is not enough: after passing through many layers, it hardly tells the first layer anything useful. With the residual, a part of it arrives directly.

## Real-life scenario

You are given an open model with 32 blocks, `d = 4096`, and a question from your boss: does it fit on our card with 24 GB? What if you do not find the number of parameters anywhere? Calculate: `12 × 4096²` is about 200 million per block, times 32 is 6.4 billion, plus the embeddings. With 2 bytes for each number, that makes about 13 GB. It fits, with room for the context. You have answered in one minute, without downloading anything.

## Common mistakes

- `x = attention(norm(x))` without `x +`.
- Two workers with the same norm layer. Each needs its own scale.
- No last norm before the output layer in a model that normalizes before.
- Expecting feed-forward to connect tokens. It never does.
- Reporting an ablation on one small task as a general truth.

## Check yourself

1. Draw the block from memory, with the shape at every arrow, for `b = 2`, `t = 10`, `d = 64`, 4 heads. This drawing is part of the exam of Phase 3.
2. In which of the two workers can the word "bank" learn about the word "river"?
3. How many parameters does a model with 6 blocks and `d = 384` have, without embeddings?
4. What if both workers added exactly 0? What would the whole model be?
