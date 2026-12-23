# E04. A threshold that respects the money
**Scenario.** The lender's model outputs default probabilities. A missed defaulter (false negative) costs 10 times as much as turning away a good applicant (false positive). The default cutoff of 0.5 treats both mistakes as equal, which is not true here.

**Task.** Implement:

- `expected_cost(y_true, p, t, cost_fp, cost_fn)`: predict 1 when `p >= t`; total cost is `false_positives * cost_fp + false_negatives * cost_fn`.
- `best_threshold(y_true, p, cost_fp, cost_fn)`: tries every unique value in `p` as a threshold, plus `np.inf` (predict nobody), and returns `(threshold, cost)` for the lowest cost. On ties return the **smallest** threshold. Return plain Python floats.

**What if** the best threshold is `np.inf`? It means that, at these costs, flagging anyone loses money. That is useful to know and should be reported, not hidden.
