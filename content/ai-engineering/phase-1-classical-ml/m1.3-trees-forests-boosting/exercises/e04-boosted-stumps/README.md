# E04. Boosting: many small corrections
**Scenario.** A delivery-time model is wrong by a different amount for every parcel. Gradient boosting fits a tiny tree to those errors, adds a fraction of it to the prediction, measures the new errors, and repeats. Each round fixes a little of what is left.

**Task.** Implement boosting for 1-D regression with squared error:

- `fit_stump(x, r)`: the best single-threshold regression stump for targets `r`. Try midpoints between distinct sorted `x` values; left value = mean of `r` where `x <= t`, right value = mean where `x > t`; choose the threshold with the smallest total squared error (ties: smallest threshold). If `x` has one distinct value return `(None, mean, mean)`. Return `(threshold, left_value, right_value)`.
- `fit_boosted(x, y, n_rounds, lr)`: start from `base = mean(y)`. Each round: residual `r = y - current_prediction`, `stump = fit_stump(x, r)`, then `current += lr * stump_prediction`. Return `{"base": base, "lr": lr, "stumps": [...]}`.
- `predict_boosted(model, x)`: `base + lr * sum(stump predictions)`.

**What if** `lr = 1` and you run many rounds? Each stump fully corrects the last residuals, so the model chases noise and overfits quickly. A smaller `lr` with more rounds is slower but usually generalises better.
