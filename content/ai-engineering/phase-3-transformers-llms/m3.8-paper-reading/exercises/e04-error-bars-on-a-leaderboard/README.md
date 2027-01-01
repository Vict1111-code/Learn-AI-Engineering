# E04. Error bars on a leaderboard

**Scenario.** A new paper puts its model at the top of a table: 71.3 % on a benchmark of 500 questions, against 70.1 % and 69.8 % for the next two. The abstract says "state of the art". A reader who asks question 3 of lesson 2, *how much noise?*, wants three numbers the paper does not give: an interval around each score, the models that are really tied with the leader, and how many questions it would take to separate them. You compute them.

NumPy and the standard library are needed. Accuracies here are fractions from 0 to 1, not percentages.

**Task.**

- `standard_error(p, n)`: `sqrt(p · (1 − p) / n)` for an accuracy `p` on `n` questions. Raise `ValueError` unless `n > 0` and `0 <= p <= 1`.
- `interval(p, n, z=1.96)`: `(p − z · se, p + z · se)`, clipped to `[0, 1]`.
- `bootstrap_interval(results, n_boot=2000, seed=0, level=0.95)`: `results` is a list of 0 and 1, one per question. Draw `n_boot` new sets of the same size with replacement (`np.random.default_rng(seed).integers(0, n, size=(n_boot, n))`), take the accuracy of each, and return the `(1 − level) / 2` and `(1 + level) / 2` quantiles of those accuracies (`np.quantile`).
- `tied_with_leader(scores, n)`: `scores` maps model names to accuracies on the same `n` questions. Return the sorted list of the **other** models whose gap to the best model is at most `1.96 · sqrt(se_best² + se_other²)`. If two models share the best score, the one whose name comes first alphabetically is the leader.
- `questions_needed(p, half_width, z=1.96)`: the smallest whole `n` for which `z · standard_error(p, n) <= half_width`.

**Why this is a piece of the project.** In at least two of your seven summaries, you check a number. "The gain is inside the noise" is a very good check to write, with the numbers from this exercise.

**What if** the three models are really tied? Then the ranking in the table is a lottery, and a second run with other seeds could reorder it. The honest sentence is "these three are indistinguishable on this benchmark". The treatment of two runs as independent is conservative: the same questions make the scores correlated, and a paired test (as in M3.7) would be sharper, if the paper published its answers per question.
