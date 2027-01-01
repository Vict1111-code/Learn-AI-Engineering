# E08. Where do the mistakes pile up?
**Scenario.** A telecom's churn model is 0.83 accurate overall. Complaints keep coming from one small region, and the dashboard shows nothing. You will compare each slice's share of the *rows* with its share of the *errors*: a region with 5% of the customers and 11% of the mistakes is where to look first. Then you will pull out the model's most confident mistakes, the ones worth reading one by one.

**Task.** Implement, with NumPy:

- `error_share_by_slice(y, pred, groups)`: a dict with one entry per group, in sorted order: `{group: {"n": ..., "errors": ..., "row_share": ..., "error_share": ...}}`. `row_share` is the group's share of all rows, `error_share` its share of all wrong predictions (`0.0` for every group when there are no errors at all). Counts are ints, shares floats.
- `over_represented(report, ratio=1.5, min_n=1)`: the groups with `n >= min_n` and `error_share >= ratio * row_share` (and at least one error), sorted by `error_share / row_share` from largest to smallest; ties in sorted group order.
- `most_confident_errors(y, p, k, threshold=0.5)`: the prediction is `1` when `p >= threshold`. Among the **wrong** rows, the confidence is `p` when the model said 1 and `1 - p` when it said 0. Return the row indices of the `k` most confident mistakes, most confident first, ties by smaller index, as a list of ints (fewer than `k` if there are fewer mistakes).

**Why this is a piece of the project.** Parts B.5 and B.6 of the report card ask for the share of errors against the share of rows for each slice, and for the 30 most confident wrong predictions sorted into buckets. These functions produce both lists; the reading and the bucket names are yours.

**What if** the most confident mistakes are all from one contract type? That is often a label problem, not a model problem: the "truth" may be wrong. The project plants exactly this (label noise in one contract type). Read the rows before you retrain anything.
