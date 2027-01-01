# E08. The sampling dial
**Scenario.** Your GPT writes product descriptions for an online shop in Port Harcourt. With greedy choice, every description says "the best quality of the best quality". With plain sampling, some descriptions drift into nonsense. You build the three dials that every text generator has, temperature, top-k and top-p, and one number that tells you when a text goes in circles.

Only NumPy is needed. `rng` is a `np.random.default_rng`.

**Task.**

- `probabilities(logits, temperature=1.0)`: the softmax of `logits / temperature`, stable for large scores. `temperature == 0` means greedy: probability 1 for the largest score (the lowest index among equals) and 0 elsewhere. Raise `ValueError` for a negative temperature.
- `top_k(probs, k)`: keep the `k` largest probabilities (the lower index wins among equals), set the rest to 0, and divide by the new sum. Raise `ValueError` if `k < 1`. A `k` larger than the vocabulary keeps everything.
- `top_p(probs, p)`: sort from the largest down and keep the smallest set whose sum is at least `p`; the rest becomes 0, then divide by the new sum. Among equals the lower index comes first. Raise `ValueError` unless `0 < p <= 1`.
- `draw(probs, rng)`: one token. Take `u = rng.random()` once and return the first index where the running sum of `probs` is larger than `u`. The same seed gives the same token.
- `repeat_share(tokens, n=3)`: the share of the `n`-grams of `tokens` (runs of `n` neighbours, overlapping) that already appeared **earlier** in the same text. Return 0.0 if there are fewer than `n` tokens. Fresh text gives a number near 0; a text that loops gives a number near 1.

**Why this is a piece of the project.** In the project you generate text and judge it. `repeat_share` puts a number on "it goes in circles", and the dials are how you answer it.

**What if** you combine them? Most generators apply the temperature first, then top-k or top-p, then draw. A low temperature with top-p = 0.9 gives text that is safe but not frozen. There is no best setting for every task: a shop description and a poem want different dials.
