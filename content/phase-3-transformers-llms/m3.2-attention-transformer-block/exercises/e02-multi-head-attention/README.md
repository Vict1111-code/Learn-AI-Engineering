# E02. Many heads, the same numbers as PyTorch
**Scenario.** Before your team trusts your own attention layer, it must give the same output as the one in PyTorch, on random inputs and with the same weights. This is the usual way to check a layer that you wrote yourself.

This exercise needs PyTorch and runs on your own computer.

**Task.** `x` has the shape `(batch, tokens, d)`.

- `split_heads(x, heads)`: from `(b, t, d)` to `(b, heads, t, d / heads)`. Head 0 gets the first `d / heads` numbers of each token, head 1 the next ones, and so on.
- `merge_heads(x)`: the exact way back.
- `class MultiHeadAttention(nn.Module)` with `__init__(self, d, heads)`:
  - `self.qkv`: one linear layer from `d` to `3 * d`, without bias. The first `d` outputs are the queries, then the keys, then the values.
  - `self.out`: a linear layer from `d` to `d`, without bias.
  - Raise `ValueError` if `d` cannot be divided by `heads`.
  - `forward(self, x, causal=False, return_weights=False)`: returns the output `(b, t, d)`, or `(output, weights)` with weights `(b, heads, t, t)`.
  - Write the attention yourself. Do not call `scaled_dot_product_attention` or `nn.MultiheadAttention`.
- `copy_weights(mine, theirs)`: copies the weights of an `nn.MultiheadAttention(d, heads, bias=False)` into your layer. Its attributes are `in_proj_weight` and `out_proj.weight`.

**What if** you write `x.reshape(b, heads, t, d // heads)` instead of a `view` followed by a `transpose`? The shape is right and nothing complains. But the numbers of different *tokens* are mixed in one head, and the future leaks into the past. One of the tests looks for this.
