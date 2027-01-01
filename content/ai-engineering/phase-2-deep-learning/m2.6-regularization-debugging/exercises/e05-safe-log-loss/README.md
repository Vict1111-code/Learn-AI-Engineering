# E05. A log loss that never says nan

**Scenario.** A clinic in Kano screens X-ray reports with a small classifier, and the nightly job prints its loss. Twice this month the report said `loss: nan`, and once `loss: inf`, and each time somebody lost a morning. The cause both times: the model was *completely* sure, a probability of exactly 0 or 1, and the formula took `log(0)`. You write the loss the way the libraries do, so that it cannot break.

**Task.** Use NumPy only. `y` holds the true labels, 0 or 1 (or class numbers for the last function).

- `log_loss(y, p, eps=1e-15)`: the mean binary cross-entropy `-(y * log(p) + (1 - y) * log(1 - p))`. First clip `p` into `[eps, 1 - eps]`, so that a probability of 0 or 1 gives a large but finite loss. Raise `ValueError` if `y` and `p` have different lengths, if they are empty, or if `y` contains anything other than 0 and 1.
- `log_loss_from_logits(y, z)`: the same loss when the model gives scores `z` (before the sigmoid). Do **not** compute the sigmoid first. Use the stable form `mean(logaddexp(0, z) - y * z)`, which is exact and never overflows, even for `z = ±1000`.
- `cross_entropy_from_logits(Z, y)`: `Z` has shape `(n, k)`, `y` holds class numbers. The mean of `-log_softmax(Z)[i, y[i]]`, where `log_softmax(Z) = Z - m - log(sum(exp(Z - m)))` with `m` the maximum of each row.

**Check yourself on paper first.** For `y = [1, 0]` and `p = [0.8, 0.1]`, the loss is `-(log 0.8 + log 0.9) / 2 ≈ 0.1643`.

**What if** you clipped with `eps = 1e-3` "to be safe"? A model that is right and 99.99 % sure would be punished as if it were only 99.9 % sure, and a model that is *wrong* and completely sure would get a loss of only about 6.9 instead of 34.5. Clipping should only catch the impossible values, not change the normal ones.

**What if** you computed `sigmoid(z)` first and then `log_loss`? For `z = 40` the sigmoid is exactly 1.0 in `float64`, so the clip decides the loss, not the model. The logits form keeps the true value. This is why PyTorch has `BCEWithLogitsLoss` and `cross_entropy` takes logits.

**Why this is a piece of the project.** Sick run 4 of your playbook, "`nan` at once", needs a healthy twin. These three functions are that twin, and the tests below are the proof that the repair works.

*Adapted from the 01 Edu subject [Neural Networks, exercise 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/neural-networks), rewritten for this course.*
