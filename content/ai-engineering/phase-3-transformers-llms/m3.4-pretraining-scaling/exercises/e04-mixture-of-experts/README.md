# E04. A mixture of experts
**Scenario.** Your team wants a model that knows more, but may not become slower. One way: instead of one feed-forward part, give each block several, the **experts**, and let a small router choose which ones each token uses. Twice the knowledge for almost the same work, in theory. In practice, the router likes to send everything to one favourite. You build the layer and the tools to watch it.

Only NumPy is needed.

**Task.** `x` has the shape `(tokens, d)`. There are `E` experts.

- `route(scores, k)`: `scores` is `(tokens, E)`, the output of the router. Returns `(chosen, weights)`, both `(tokens, k)`: the `k` experts with the highest scores, best first, and their weights, a softmax over **only these k** scores. With equal scores, the lower number comes first.
- `moe_forward(x, router, w1, w2, k)`: `router` is `(d, E)`, `w1` is `(E, d, h)` and `w2` is `(E, h, d)`. Expert `e` calculates `relu(x @ w1[e]) @ w2[e]`. The output of a token is the weighted sum of its `k` experts. Calculate each expert only for its own tokens.
- `balance_loss(scores, chosen)`: `E` times the sum over all experts of `f_e · p_e`. `f_e` is the share of all choices (tokens times k) that went to expert `e`, and `p_e` is the mean probability of expert `e` after a softmax over **all** E scores. A perfectly even router gives 1.0.
- `dropped_share(chosen, E, capacity_factor)`: every expert can take at most `ceil(capacity_factor · tokens · k / E)` choices. They are handed out token by token, in order. Return the share of choices that found no room.
- `parameter_counts(shared, per_expert, E, k)`: `shared` are the parameters that every token uses, `per_expert` those of one expert, summed over all layers. Returns `(total, active)`.

**What if** a router sends 90% of the tokens to one expert? The others learn nothing, the favourite is overloaded, and you pay for E experts in memory while using one. The balance loss is added to the training loss with a small factor, so that the router learns to share.
