# Worked examples: Attention and the transformer block

## Example 1. One row by hand

A query meets three keys with the scores 2, 1 and 1. With `e² = 7.39` and `e¹ = 2.72`, the shares are `7.39 / 12.83 = 0.58`, `0.21` and `0.21`. The values 10, 20 and 30 give `0.58 × 10 + 0.21 × 20 + 0.21 × 30 = 16.3`.

**Scenario.** *What if the first score becomes minus infinity through a mask?* Its share is 0. The other two get 0.5 each, and the result is 25.

## Example 2. The two meanings of True

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
import torch.nn.functional as F

x = torch.tensor([[[1.0, 0.0], [0.0, 1.0], [5.0, 5.0]]])
allowed = torch.ones(3, 3, dtype=torch.bool).tril()
y = F.scaled_dot_product_attention(x, x, x, attn_mask=allowed)
print("first token:", y[0, 0].tolist())
y = F.scaled_dot_product_attention(x, x, x, is_causal=True)
print("first token:", y[0, 0].tolist())
```

It prints:

```text
first token: [1.0, 0.0]
first token: [1.0, 0.0]
```

**Scenario.** The first token of a causal model can only see itself, so it must get its own value back. *What if it does not?* Then your mask is the wrong way round. This is the fastest check there is.

## Example 3. Which part is broken?

| What you see | Look here first |
|---|---|
| Training loss near 0 after a few steps | the mask, or the split into heads |
| Learns, but mixes up who did what | positions |
| Two blocks learn, twelve do not | residual, normalization, starting values |
| Good in training, nonsense when writing | positions that start again at 0 |

## Example 4. Parameters in your head

`d = 1024` and 24 blocks: `12 × 1024² ≈ 12.6 million` per block, together about 300 million.

**Scenario.** *What if you double `d`?* Four times as many. *And if you double the number of blocks?* Only twice as many.

## Example 5. Copying and the context

A chat contains the order number at the top. The model should repeat it at the end.

**Scenario.** *Why does it work for a number it has never seen?* It does not know the number. It looks for the place where the same beginning stood, and takes what came next. *When does it fail?* When the first line has dropped out of the context, or when two similar numbers appear in the text.
