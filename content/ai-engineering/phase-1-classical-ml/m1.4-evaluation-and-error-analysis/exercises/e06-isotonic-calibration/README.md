# E06. Repair the probabilities: isotonic calibration
**Scenario.** Model B, the boosted churn model of the project, ranks customers well but says "0.9" for customers who leave only about half of the time. The finance team wants probabilities it can multiply by the cost of a retention offer. Isotonic calibration keeps the model's *order* and replaces its numbers with the churn rates actually seen, under one rule: a higher score may never get a lower probability.

**Task.** Implement, with NumPy:

- `pav(values)`: the **pool adjacent violators** algorithm. `values` is a 1-D sequence (already in score order). Return a float array of the same length that never goes down, and is as close as possible to `values` in squared error. Walk from left to right and keep blocks of `(sum, count)`. Add each value as a new block; while the last block's mean is **lower** than the one before it, merge the two. At the end, every position gets the mean of its block.
- `fit_isotonic(scores, y)`: sort the rows by score with a stable sort, run `pav` on the labels in that order, and return `(sorted_scores, fitted)`.
- `apply_isotonic(model, new_scores)`: `model = (sorted_scores, fitted)`. For each new score, return the fitted value of the **last** training point whose score is at most the new score. A score below every training score gets the first fitted value. Use `np.searchsorted(sorted_scores, new_scores, side="right") - 1`, clipped at 0.

**Why this is a piece of the project.** Part B.3 asks for a calibrated version of model B, fitted without test rows, with a reliability table before and after. Fit on the validation rows, apply to the test rows, and recompute ECE with your exercise E03.

**What if** you fitted the calibration on the test rows? The reliability table on those same rows would look nearly perfect, because the map was built from them. It says nothing about new customers. Calibrate on validation rows, judge on test rows.
