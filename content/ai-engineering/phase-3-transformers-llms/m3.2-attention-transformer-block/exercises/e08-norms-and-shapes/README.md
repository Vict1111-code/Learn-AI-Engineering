# E08. Norms, shortcuts and shapes
**Scenario.** You review a pull request for the block. The author says "the shapes are fine, it runs". You want three things that running does not prove: that the normalization really gives each token mean 0 and spread 1, that every part is **added** to the stream, and a table of the shape after every step, which a reviewer can check against the code line by line.

Only NumPy is needed.

**Task.**

- `layer_norm(x, gamma, beta, eps=1e-5)`: over the last axis, subtract the mean, divide by `sqrt(variance + eps)`, then multiply by `gamma` and add `beta`. Use the variance that divides by the number of values (NumPy's default).
- `rms_norm(x, weight, eps=1e-6)`: divide by `sqrt(mean(x²) + eps)` over the last axis, then multiply by `weight`. No mean is subtracted.
- `pre_norm_block(x, attention, feed_forward, norm1, norm2)`: the four arguments after `x` are functions from an array to an array of the same shape. Return `h + feed_forward(norm2(h))`, where `h = x + attention(norm1(x))`.
- `shape_trace(batch, tokens, d, heads, hidden)`: a list of `(name, shape)` pairs for one block, in this order:

  | name | shape |
  |---|---|
  | `"input"` | `(batch, tokens, d)` |
  | `"qkv"` | `(batch, tokens, 3 * d)` |
  | `"heads"` | `(batch, heads, tokens, d // heads)` |
  | `"scores"` | `(batch, heads, tokens, tokens)` |
  | `"mixed"` | `(batch, heads, tokens, d // heads)` |
  | `"merged"` | `(batch, tokens, d)` |
  | `"hidden"` | `(batch, tokens, hidden)` |
  | `"output"` | `(batch, tokens, d)` |

  Raise `ValueError` if `d` cannot be divided by `heads`.
- `block_parameters(d, hidden, bias=True, norm="layer")`: attention has four `d × d` matrices (plus `4 d` biases with `bias`), the feed-forward part has two matrices `d × hidden` and `hidden × d` (plus `hidden + d` biases with `bias`), and there are two norms: `"layer"` has `2 d` parameters each (gamma and beta), `"rms"` has `d` each. Raise `ValueError` for another `norm`.

**Why this is a piece of the project.** The annotated block must come with a diagram of the shapes and tests. `shape_trace` is that diagram as data, and `block_parameters` is the number that your notes must state.

**What if** the "scores" line were `(batch, tokens, tokens, heads)`? The code might still run, with the softmax over the wrong axis. A table of shapes, checked in a test, catches this in review.

**What if** you use GPT-2's numbers, `d = 768`, `hidden = 3072`, with biases and layer norm? You get 7,087,872 per block, and twelve blocks give 85 million. Add the tables and you are at the famous 124 million.
