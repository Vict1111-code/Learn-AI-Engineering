# E03. Is 0.8 really 80%? Calibration
**Scenario.** A lender's model says "0.8 probability of repaying". The lender prices loans from that number. If, among all loans scored near 0.8, only 60% repay, the price is wrong even when the ranking (AUC) is excellent.

**Task.** Implement:

- `brier_score(y_true, p)`: mean of `(p - y)^2`.
- `reliability_bins(y_true, p, n_bins=10)`: split `[0, 1]` into `n_bins` equal-width bins (a probability of exactly 1.0 belongs to the last bin). For each **non-empty** bin, in order, return `(mean_predicted, fraction_positive, count)`.
- `expected_calibration_error(y_true, p, n_bins=10)`: `sum(count / n * abs(fraction_positive - mean_predicted))` over the bins.

**What if** you only look at AUC? A model whose probabilities are all squashed toward 0.5 can rank perfectly and still be badly calibrated. Calibration is a separate property you must measure.
