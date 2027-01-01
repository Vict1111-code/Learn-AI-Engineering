# E07. Two models, the same rows: a paired comparison
**Scenario.** Model A scores 0.736 accuracy and model B 0.752 on the same 500 customers. Their separate bootstrap intervals overlap, and a manager says "so they are the same". But B differs from A on only a handful of rows, and on those rows B is the one that is right. Resampling the rows *once* for both models keeps that pairing and answers the real question: how big is B's advantage, and could it be zero?

**Task.** Implement, with NumPy:

- `disagreements(y, pred_a, pred_b)`: `(only_a_right, only_b_right)`, the number of rows where exactly one model is right, as plain ints.
- `paired_bootstrap_diff(y, pred_a, pred_b, metric, n_boot=1000, alpha=0.05, seed=0)`: make `rng = np.random.default_rng(seed)`. For each of `n_boot` rounds draw `idx = rng.integers(0, n, size=n)` and record `metric(y[idx], pred_b[idx]) - metric(y[idx], pred_a[idx])`, the **same** rows for both models. Return `(diff, lo, hi)`: the difference on all rows, and the `alpha / 2` and `1 - alpha / 2` percentiles (`np.percentile`) of the recorded differences, as floats.
- `verdict(lo, hi)`: `"B is better"` when `lo > 0`, `"A is better"` when `hi < 0`, else `"no clear winner"`.

**Why this is a piece of the project.** Part B.4 of the report card asks for a paired bootstrap interval for the difference between the two churn models on one metric, and a plain-language verdict. These are those three lines of the report.

**What if** you resampled rows separately for each model? The two resamples would disagree for reasons that have nothing to do with the models, the interval for the difference would be much wider, and a real gain could disappear inside it. Pairing removes the noise that both models share.
