# E05. Attention for one word
**Scenario.** A colleague's attention layer gives every token almost the same mixture, and the model learns nothing. You suspect the scaling. Before you look at the big code, you write the smallest version, one query against a few keys, and measure what the scale and the temperature do to the weights.

Only NumPy is needed.

**Task.**

- `softmax_t(scores, temperature=1.0)`: the softmax over the last axis of `scores / temperature`. Subtract the maximum first, so that scores like 1,000 give no warning. Raise `ValueError` if `temperature <= 0`.
- `one_query(q, K, V)`: `q` has shape `(d,)`, `K` is `(n, d)` and `V` is `(n, dv)`. The scores are `K @ q / sqrt(d)`. Returns `(weights, output)`, with weights `(n,)` that add up to 1 and output `(dv,)`, the weighted sum of the rows of `V`.
- `entropy(weights)`: `-sum(w * log(w))` in nats, where a weight of 0 adds nothing. One weight of 1 gives 0. `n` equal weights give `log(n)`: the most uncertain a row can be.
- `score_spread(d, n=2000, seed=0)`: draw `Q` and then `K`, both of shape `(n, d)`, from a standard normal with `np.random.default_rng(seed)`. Row `i` of each is one query and one key, so there are `n` raw scores, `(Q * K).sum(axis=1)`. Return `(raw, scaled)`: the standard deviation of the raw scores, and of the raw scores divided by `sqrt(d)`.

**Why this is a piece of the project.** The annotated block explains every line. After this exercise, the line with `sqrt(d)` gets a comment with a number in it, not a guess.

**What if** you forget `sqrt(d)`? With `d = 64`, raw scores spread about eight times as wide. The softmax then puts almost all weight on one key, its gradient is close to zero, and training stalls. `score_spread` shows it, and `entropy` measures it.

**What if** the temperature goes towards 0? The row turns into a hard choice of the best key. Towards infinity, it becomes a plain average. The same dial appears again in Module 3.3, when the model writes.
