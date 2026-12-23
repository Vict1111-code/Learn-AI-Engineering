# E01. A split you can reproduce
**Scenario.** A mobile-data reseller wants to predict which customers will cancel (churn). Only 12% of customers churn. Before any model exists, the team must agree on one fixed way of splitting customers into a training set and a test set, so that every experiment is judged on the same unseen customers.

**Task.** Implement `split_indices(n, test_frac, seed, stratify=None)` returning `(train_idx, test_idx)` as sorted NumPy integer arrays.

- `test_idx` has `round(n * test_frac)` entries (when `stratify` is given, each class contributes `round(class_size * test_frac)` entries).
- The two sets are disjoint and together cover `0..n-1` exactly once.
- Same seed gives the same split; a different seed gives a different one.
- When `stratify` (an array of labels, length `n`) is given, each class keeps about the same share in the test set as in the whole data.
- Use `np.random.default_rng(seed)`. Do not touch global random state.

**What if** you split with no seed? Your accuracy changes from run to run, and you can no longer tell whether a code change helped or you simply got an easier test set.
