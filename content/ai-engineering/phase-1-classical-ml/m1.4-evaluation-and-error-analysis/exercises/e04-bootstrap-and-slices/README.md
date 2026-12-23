# E04. How sure are you? Bootstrap intervals and slice reports
**Scenario.** Your test accuracy is 0.84 on 200 rows. Is the next model's 0.86 really better? And is 0.84 the same for every customer group, or is one group quietly at 0.60 while another carries the average?

**Task.** Implement:

- `bootstrap_ci(y_true, y_pred, metric, n_boot=1000, alpha=0.05, seed=0)`: draw `n_boot` resamples of row indices **with replacement** using `rng = np.random.default_rng(seed)` and `rng.integers(0, n, size=n)` for each, compute `metric(y_true[idx], y_pred[idx])`, and return `(lo, hi)`: the `alpha/2` and `1 - alpha/2` percentiles (`np.percentile`) of those values.
- `slice_report(y_true, y_pred, groups)`: for each distinct group value return `{group: {"n": n, "accuracy": acc}}`, with groups in sorted order.
- `worst_slice(report, min_n=1)`: the group with the lowest accuracy among those with `n >= min_n`; ties go to the group that sorts first. Return `None` if no group qualifies.

**What if** a group has 3 rows and accuracy 0? It looks like a disaster but could be bad luck; that is why `min_n` exists and why you report counts next to every rate.
