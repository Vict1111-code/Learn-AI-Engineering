# E08. A small forest for seven kinds of land
**Scenario.** A conservation office in the Mambilla highlands wants to map land cover (forest, grassland, tea, farmland and so on) from a few measurements per plot: elevation, slope, distance to water. There are several classes, not two. You will grow a tiny random forest whose trees are single questions (stumps), each trained on a bootstrap sample and allowed to look at only a few columns, and let them vote.

**Task.** Implement, with NumPy. Labels are integers `0 .. n_classes - 1`. Count labels with comparisons or `np.unique`, not `np.bincount` (the browser's NumPy is 32-bit and refuses 64-bit labels there).

- `best_stump(X, y, features)`: over the columns listed in `features`, and over thresholds halfway between neighbouring distinct sorted values, find the split with the largest Gini gain `gini(y) - (n_l / n * gini(left) + n_r / n * gini(right))`, where `gini = 1 - sum(share_k ** 2)` over the classes present. Rows with `X[:, j] <= t` go left. Ties: the first feature in `features`, then the smallest threshold. Return `(feature, threshold, left_label, right_label)`, where each label is the majority class on that side (ties: the smallest label). If no column in `features` has two distinct values, return `(None, None, m, m)` with `m` the majority of `y`.
- `fit_forest(X, y, n_trees, max_features, seed)`: make `rng = np.random.default_rng(seed)`. For each tree, in this order: `rows = rng.integers(0, n, size=n)`, then `features = sorted(rng.choice(n_features, size=max_features, replace=False).tolist())`, then `best_stump(X[rows], y[rows], features)`. Return the list of stumps.
- `predict_forest(forest, X, n_classes)`: each stump votes for `left_label` when `X[:, feature] <= threshold`, else `right_label` (a stump with feature `None` always votes for its label). Return the class with the most votes for each row, ties going to the smallest label.
- `per_class_recall(y, pred, n_classes)`: a list with, for each class, the share of its rows predicted correctly, or `None` if the class has no rows.

**Why this is a piece of the project.** The project's forest is scikit-learn's, but you must explain what it does: bootstrap rows, a random subset of columns at each split, a vote. Writing the smallest version of it is the surest way to know. `per_class_recall` is the check that no class is quietly ignored.

**What if** one class has only 2% of the plots? The vote can ignore it entirely and accuracy barely moves. `per_class_recall` shows a 0 for that class at once; accuracy never would.

*Adapted from the 01 Edu subject [forest-cover-type-prediction](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/forest-cover-type-prediction), rewritten for this course.*
