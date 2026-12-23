# E01. Attention with nothing but NumPy
**Scenario.** You will use attention in every module from now on, and it hides its mistakes well: a wrong mask or a softmax over the wrong axis still gives numbers of the right shape. So you build it once by hand, and compare it with numbers that PyTorch calculated.

**Task.** Arrays have the shape `(..., tokens, dimension)`. The dots stand for any number of dimensions in front, such as batch and heads.

- `softmax(x)`: over the **last** axis. It must work for very large numbers without a warning, and for `-inf`, which becomes exactly 0.
- `causal_mask(n)`: a boolean array `(n, n)`. Row `i`, column `j` is `True` if token `i` **may look at** token `j`, that is at itself and everything before it.
- `padding_mask(lengths, n)`: for a batch of texts with different lengths, filled up on the right to `n` tokens. A boolean array `(batch, 1, n)`, `True` for real tokens.
- `attention(q, k, v, mask=None)`: returns `(output, weights)`.
  - Scores are `q @ k` transposed, divided by the square root of the dimension of `k`.
  - Where the mask is `False`, the weight must be exactly 0.
  - If the dimensions of `q` and `k` differ, or a token may look at nothing at all, raise `ValueError`.

**Example.** `causal_mask(3)` is

```
[[ True False False]
 [ True  True False]
 [ True  True  True]]
```

**What if** you set the forbidden weights to 0 *after* the softmax? Then the rest of the row no longer adds up to 1, and the last tokens of a text get larger outputs than the first ones. That is why the mask works on the scores.

**Hint.** `causal_mask(n) & padding_mask(lengths, n)` gives you both rules at once, thanks to broadcasting.
