# E01. Three samplers
**Scenario.** The same model can sound dull, lively or confused, depending only on how you pick the next token from its probabilities. Every API has the same three dials for this: temperature, top-k and top-p. Your product team wants to know what each one really does, and you want to be sure that your own code does exactly what the documentation of those APIs says.

Only NumPy is needed. `logits` is always a 1-D array of scores, one per token.

**Task.**

- `softmax(logits, temperature=1.0)`: the probabilities after dividing by the temperature. It must work for scores of 1,000, and for scores of `-inf`, which get probability 0. Temperature 0 is not allowed here: raise `ValueError` for any temperature that is not above 0.
- `top_k(logits, k)`: returns new logits where every token that is not among the `k` highest is `-inf`. With ties at the border, keep all tokens whose score equals the k-th highest. `k` larger than the vocabulary keeps everything. Raise `ValueError` for `k < 1`.
- `top_p(logits, p)`: nucleus sampling. Sort the probabilities from high to low, and keep the smallest set from the top whose sum is **at least** `p`. The most likely token is always kept. Everything else becomes `-inf`. `p` must be in (0, 1], otherwise `ValueError`.
- `sample(logits, rng, temperature=1.0, k=None, p=None)`: temperature first, then top-k, then top-p, then draw one token with `rng.choice`. `temperature=0` means: take the highest score, no randomness, and the first one if there is a tie.
- `entropy(logits)`: how unsure the distribution is, in nats, `−Σ p log p`, with `0 · log 0 = 0`.

**What if** the model is sure, with one token at 95%? Then top-p 0.9 keeps only that token, while top-k 40 still keeps 39 tokens that share 5%. And when the model is unsure, top-p keeps many tokens, while top-k still keeps 40. That is why top-p adapts and top-k does not.
