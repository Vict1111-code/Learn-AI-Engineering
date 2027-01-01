---
id: c02
title: "A small transformer in five pieces"
minutes: 60
---

## In plain words

Picture a meeting where everyone may speak, but each person may only listen to those who spoke before them. Before answering, each person decides whose earlier words matter most for them and mixes those in. That is self-attention with a mask. A transformer block adds a short moment of thinking on your own (the small MLP), a way to keep what you already knew (the residual connection) and a calm voice (the normalization). Stack a few of these blocks and you have the model. Remember: only attention is new here; the other pieces you already know.

## Concept

You saw in Module 2.5 that attention looks back at any distance in one step. Now you turn this into a model. A transformer sounds like a large machine, but it consists of five small pieces, and you already know four of them: embeddings, a normalization, a small MLP, and residual connections. Only **self-attention** is new. This guide gives you enough to build it. Module 3.2 goes much deeper, so accept a few things here as "it works like this for now".

## Deep dive

**Piece 1: token and position.** Look up a vector for each character, and add a second learned vector for its *position*, 0 to 63. Attention alone does not know the order, so without this piece the model would read a bag of letters.

**Piece 2: self-attention.** Every position asks a question and looks for answers in all earlier positions. From each vector `x` three others are computed by linear layers:

- the **query**: what am I looking for?
- the **key**: what do I offer?
- the **value**: what do I pass on if I am chosen?

The score between two positions is `query · key`. Divide by the square root of their length, turn the scores of each row into weights with a softmax, and take the weighted sum of the values:

`softmax(Q @ K.T / sqrt(d)) @ V`

**The mask.** Position `t` must not see `t + 1`, because this is the answer. So set the scores of all later positions to minus infinity *before* the softmax. Their weight becomes exactly 0. This is the most important line in the whole project. If you forget it, the loss becomes wonderful and the model is worthless.

**Several heads.** Split the vector into 4 parts, let each do its own attention, and join them again. One head can look for the last space, another for the last name.

**Piece 3: a small MLP** for each position alone: a layer to four times the size, a GELU, and a layer back. Attention *collects* information, the MLP *works* with it.

**Piece 4: residual connections and layer norm.** One block is `x = x + attention(norm(x))`, then `x = x + mlp(norm(x))`. You know the reason for the plus from Module 2.4. The normalization before each part keeps the numbers in range.

**Piece 5: the end.** One more layer norm, then a linear layer to 65 scores.

**Sizes that work on a laptop:** context 64, vectors of 128, 4 heads, 4 blocks. That is about 818,000 parameters and 3.3 MB in a file. AdamW with a learning rate around 0.002, a short warmup, cosine decay, and clipping at 1.0. Small starting weights (a standard deviation of 0.02) keep the first loss near 4.17.

**Build it in this order,** and test each step: one head without a mask, check the shapes. Add the mask, check with the test below. Several heads, and the result has the same shape. One block. Four blocks. One batch by heart. Then train.

**May you use `F.scaled_dot_product_attention`?** Write your own version first. Then compare it with this function in a test, and use the faster one for training.

## Technical example

One attention head by hand, on five made-up positions. We test the mask the way the checker does: change the future, and see who notices.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
import torch.nn.functional as F
from torch import nn

torch.manual_seed(0)
T, D = 5, 8
to_q, to_k, to_v = (nn.Linear(D, D, bias=False) for _ in range(3))

def head(x, masked=True):                                       # x: (T, D)
    q, k, v = to_q(x), to_k(x), to_v(x)
    scores = q @ k.T / D ** 0.5                                 # (T, T): row = who asks, column = who answers
    if masked:
        later = torch.triu(torch.ones(T, T, dtype=torch.bool), diagonal=1)
        scores = scores.masked_fill(later, float("-inf"))
    weights = scores.softmax(dim=1)
    return weights @ v, weights

x = torch.randn(T, D)
out, weights = head(x)
print("weights, one row per position:")
for row in weights.tolist():
    print("  ", " ".join(f"{w:.2f}" for w in row))
print("same as PyTorch:", torch.allclose(out, F.scaled_dot_product_attention(to_q(x)[None], to_k(x)[None], to_v(x)[None], is_causal=True)[0], atol=1e-6))

future = x.clone()
future[3:] += 1.0                                               # change positions 3 and 4 only
for masked in (True, False):
    moved = (head(future, masked)[0] - head(x, masked)[0]).abs().sum(dim=1) > 1e-6
    print(f"{'with' if masked else 'without'} mask, positions that noticed:", torch.where(moved)[0].tolist())
```

Running it prints:

```text
weights, one row per position:
   1.00 0.00 0.00 0.00 0.00
   0.50 0.50 0.00 0.00 0.00
   0.32 0.38 0.30 0.00 0.00
   0.27 0.20 0.30 0.23 0.00
   0.21 0.23 0.22 0.16 0.18
same as PyTorch: True
with mask, positions that noticed: [3, 4]
without mask, positions that noticed: [0, 1, 2, 3, 4]
```

Each row adds up to 1, and everything above the diagonal is 0. Position 0 can only look at itself. In the last two lines you see the test that matters: with the mask, only the changed positions notice. Without it, *all* of them do, including those that come before. Copy this test into your project on the first day.

## Real-life scenario

A student is proud: after ten minutes, his transformer has a loss of 0.06. He writes to the group. Then he samples, and the model produces "MO:MO:MO:MO:". (This is real output from my own test without a mask.) What if he had changed one letter at the end of the input and watched the first output? He would have seen it move. The mask was built correctly, but it was applied *after* the softmax. The model had read the answers during training. When it writes alone, there is no future to read, and it has learned nothing else.

## Common mistakes

- No mask, a mask after the softmax, or a mask with the wrong triangle.
- Forgetting the positions.
- `view` instead of `transpose` when joining the heads. The shape is right and the content is mixed.
- Feeding more than 64 characters when sampling.
- Looking for a better learning rate while the model cannot yet memorize one batch.

## Check yourself

1. Why must the mask use minus infinity and not zero?
2. What shape do the attention weights have for `B` texts of `T` characters with 4 heads?
3. What if you remove the position vectors? Which texts can the model no longer tell apart?
4. Attention compares every position with every other. What happens to the work when you double the context?
