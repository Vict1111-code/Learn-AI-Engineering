# E03. Bagging and the out-of-bag trick
**Scenario.** One tree is jumpy: change a few rows and it changes shape. A random forest trains many trees, each on a different bootstrap sample (rows drawn with replacement), and lets them vote. Each tree never sees about a third of the rows, and those *out-of-bag* rows give a free honest score.

**Task.** Implement:

- `bootstrap_sample(n, seed)`: returns `(in_bag, oob)`. `in_bag` is `n` indices drawn **with replacement** from `0..n-1` using `np.random.default_rng(seed)` (keep order as drawn); `oob` is the sorted array of indices that were never drawn.
- `majority_vote(preds)`: `preds` has shape `(n_models, n_samples)` of non-negative integer labels; return the most voted label per column; ties go to the smallest label.
- `oob_predictions(n, fit_predict, n_models, seed)`: for model `m` in `range(n_models)`, draw `in_bag, oob = bootstrap_sample(n, seed + m)`, call `fit_predict(in_bag, oob)` which returns one predicted label per `oob` row, and collect the votes per row. Return an integer array of length `n` with the majority OOB vote per row, and `-1` for rows that were never out-of-bag.

**What if** you scored a forest on its own in-bag rows? Every tree has seen those rows, so the score is inflated. OOB rows are unseen by the tree that votes on them, which is why OOB error is a fair estimate.
