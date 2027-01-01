# E05. Importance you can trust: shuffle one column
**Scenario.** A forest for a subscription service ranks `random_code`, a meaningless code with a thousand values, as the third most important column. Impurity importance rewards columns with many distinct values, because they offer many thresholds to split on. Permutation importance asks a fairer question on held-out rows: *if I shuffle this one column, so that it carries no information, how much worse does the model get?*

**Task.** Implement, with NumPy:

- `permutation_importance(predict, X, y, metric, n_repeats=5, seed=0)`: `predict(X)` returns predictions for a 2-D array, and `metric(y, pred)` returns a score where higher is better. Compute `base = metric(y, predict(X))`. Make **one** generator `rng = np.random.default_rng(seed)`. For each column `j` in order, and for each repeat in order, copy `X`, replace column `j` with `rng.permutation` of that column, and record `base - metric(y, predict(X_shuffled))`. Return a float array with the mean drop of each column. Never change `X` itself.
- `rank_features(importances, names)`: the names sorted from the largest importance to the smallest; ties keep the input order.

**Why this is a piece of the project.** Part C of the project asks you to show impurity importance next to permutation importance on held-out rows, and to call out `random_code`. This is the second half of that table, and a test in the project checks that the useless column is not in the top two.

**What if** two columns are near copies, for example income in naira and income in thousands? Shuffle one, and the model still has the other, so *both* look unimportant. Permutation importance measures what the model loses, not what the world depends on. Group copies and shuffle them together when you can.
