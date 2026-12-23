# E02. ROC AUC without a library
**Scenario.** Your model outputs scores, not labels, and you have not chosen a threshold yet. ROC AUC answers: *if I pick one random positive and one random negative, how often does the positive get the higher score?* That is exactly the quantity you will compute.

**Task.** Implement:

- `roc_auc(y_true, scores)`: the probability that a random positive outscores a random negative, with ties counting as one half. Use ranks (average rank for tied scores), not a loop over all pairs: `auc = (sum_of_positive_ranks - n_pos*(n_pos+1)/2) / (n_pos * n_neg)`. Return `float('nan')` if either class is missing.
- `roc_points(y_true, scores)`: the ROC curve as a list of `(fpr, tpr)` pairs, one for each distinct score threshold from highest to lowest, starting with `(0.0, 0.0)` and ending with `(1.0, 1.0)`. A threshold flags every row with `score >= threshold`.

**What if** the scores are rescaled, say squared when they are positive? Only the order matters, so AUC does not change. That is also its weakness: it cannot tell you whether 0.9 really means 90%. Lesson two covers calibration.
