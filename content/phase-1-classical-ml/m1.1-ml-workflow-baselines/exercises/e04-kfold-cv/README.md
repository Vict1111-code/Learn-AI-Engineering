# E04. Ask the data five times
**Scenario.** One train/test split can be lucky. With 600 customers, moving 30 of them between sets can shift accuracy by a point or two. The team wants an average over several splits and a sense of the spread.

**Task.** Implement:

- `kfold_indices(n, k, seed)`: a list of `k` `(train_idx, val_idx)` pairs. Every row is in exactly one validation fold; fold sizes differ by at most 1; the rows are shuffled with `np.random.default_rng(seed)`; arrays are sorted. Raise `ValueError` if `k < 2` or `k > n`.
- `cross_validate(evaluate, n, k, seed)`: call `evaluate(train_idx, val_idx)` (returns one float score) for each fold and return `{"scores": [...], "mean": m, "std": s}` where `std` is the population standard deviation (`np.std`).

**What if** one fold's score is far below the others? The model may depend on a rare subgroup that only appears in that fold. A mean alone would hide this, which is why you report the standard deviation and look at the individual scores.
