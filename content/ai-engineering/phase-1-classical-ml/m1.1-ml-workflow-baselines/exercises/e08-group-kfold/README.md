# E08. Folds by customer
**Scenario.** The churn table has one row per customer per month, six months each. Exercise E04 shuffled *rows* into folds, so the same customer's January can train the model while their February validates it. The score is then too good, as example 8 of this module showed. The team needs folds where each customer sits in exactly one validation fold with all of their rows.

**Task.** Implement, with NumPy:

- `group_kfold(groups, k, seed)`: `groups` has one group id per row (numbers or strings). Take the sorted distinct ids, shuffle them with `np.random.default_rng(seed).permutation`, and cut them into `k` parts with `np.array_split`. Fold `i` validates on every row whose group is in part `i` and trains on all other rows. Return a list of `k` pairs `(train_idx, val_idx)`, each a sorted integer array. Raise `ValueError` if `k < 2` or `k` is larger than the number of distinct groups.
- `folds_are_clean(folds, groups)`: `True` only when, in every fold, no group id appears on both sides, **and** every row index appears in exactly one validation fold over all folds.

**Why this is a piece of the project.** The project's cross-validation must be grouped by `customer_id`, with a unit test proving that no customer is on both sides. These two functions are that fold maker and that test.

**What if** some customers have 60 rows and most have 2? Folds with the same number of *customers* can then have very different numbers of *rows*. Print the row count of each fold; if one is far off, balance the parts by rows instead (scikit-learn's `GroupKFold` does that).
