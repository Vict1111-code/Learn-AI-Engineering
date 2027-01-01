# E06. Is the curve still rising?

**Scenario.** Papers love a figure with the loss falling as the data grows, and a sentence like "performance has not saturated". Two claims hide in it: that more data would still help, and by how much. You read the points off the figure, fit the curve that scaling papers use, a **power law** `loss = a · size^(−b)`, and answer with numbers: what would doubling the data buy, and is it worth it? For accuracy curves, you find where the curve flattens.

Only NumPy is needed.

**Task.**

- `fit_power_law(sizes, losses)`: a power law is a straight line on a log-log plot: `log(loss) = log(a) − b · log(size)`. Fit that line with least squares (`np.polyfit` of degree 1 on the logs) and return `(a, b)` as floats. Raise `ValueError` for fewer than two points, or for a size or loss that is not above 0.
- `predict(a, b, size)`: the loss the law predicts at `size`.
- `gain_per_doubling(a, b, size)`: how much the loss falls from `size` to `2 · size`.
- `worth_more_data(sizes, losses, min_gain)`: fit the law, and return `True` if doubling the **largest** measured size is predicted to lower the loss by more than `min_gain`.
- `plateau_start(scores, tol)`: `scores` are accuracies at growing sizes (higher is better). Return the first index `i` from which no later score is more than `tol` above `scores[i]`, that is, `max(scores[i:]) − scores[i] <= tol`. The last index always qualifies.

**Why this is a piece of the project.** The scaling summary of your project has to explain where Kaplan and Chinchilla disagree. Fitting a law to a few points yourself shows you how much the answer depends on which points you use.

**What if** you extend the line far beyond the last point? A power law has no floor, so it predicts that the loss goes on falling forever. Real curves flatten at the noise of the data itself, which is why Chinchilla's law has an extra constant term. A prediction ten times beyond the largest measured size is a guess, and your summary should call it one.

*Adapted from the 01 Edu subject [model-selection-methodology, exercise 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/model-selection-methodology), rewritten for this course.*
