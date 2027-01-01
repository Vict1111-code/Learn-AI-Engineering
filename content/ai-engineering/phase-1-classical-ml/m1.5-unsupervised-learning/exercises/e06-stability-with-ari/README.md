# E06. Would the segments survive a refresh?

**Scenario.** The marketing team of a pay-TV company in Accra will rebuild its customer segments every quarter. If a new quarter's data produces different groups, the campaigns built on the old ones are wasted. Lesson two calls this **stability**: cluster many resamples of the data and measure how much each result agrees with the clustering of the full data. To measure agreement between two groupings whose names are arbitrary, you need the **adjusted Rand index** (ARI): 1 means the same grouping, about 0 means no better than chance.

**Task.** NumPy and stdlib only (`math.comb` is useful).

- `contingency(a, b)`: an integer array with one row per label of `a` and one column per label of `b`, both in sorted order. Cell `[i, j]` counts the items that have the `i`-th label in `a` and the `j`-th in `b`. Raise `ValueError` if the lists are empty or differ in length.
- `adjusted_rand_index(a, b)`: with `index` the sum of `comb(cell, 2)` over all cells, `sum_a` and `sum_b` the sums of `comb(total, 2)` over the row totals and the column totals, and `n` the number of items:
  - `expected = sum_a * sum_b / comb(n, 2)` and `best = (sum_a + sum_b) / 2`;
  - return `(index - expected) / (best - expected)`, or `1.0` when `best == expected` (for example when both put everything in one group).
- `bootstrap_stability(X, k, cluster_fn, repeats=20, seed=0)`: `cluster_fn(X, k, seed)` returns one label per row.
  1. `reference = cluster_fn(X, k, seed)` on the full data.
  2. `rng = np.random.default_rng(seed)`. For `r` in `0 .. repeats - 1`: draw `idx = rng.integers(0, n, n)` (rows with replacement), cluster `X[idx]` with seed `seed + 1 + r`, and score the ARI between `reference[idx]` and the new labels.
  3. Return `(mean_of_scores, list_of_scores)`. Raise `ValueError` if `repeats < 1`.

**Why this is a piece of the project.** Part B, step 3 of the Customer Segments Audit asks for "a stability score per `k` (bootstrap, at least 20 repeats, ARI against the full-data clustering)". This is that function. Pass your own k-means from E01 as `cluster_fn`.

**What if** you compare labels directly instead of using the ARI? k-means may call the same group "0" in one run and "2" in the next. Plain matching would say the runs disagree when they are identical, and two random labelings with three groups would still "agree" a third of the time.

**What if** every `k` looks stable? Run the same check on data with no structure (E07). If noise is as stable as your data, stability alone proves nothing.
