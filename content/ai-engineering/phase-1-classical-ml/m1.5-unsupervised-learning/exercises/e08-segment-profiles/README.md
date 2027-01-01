# E08. Say what each segment is, in one sentence

**Scenario.** You have clustered 3,000 customers of a solar-kit company and the clusters are stable. The sales director does not want centres in standard units, but an answer to "who are these people?" Lesson one says a clustering is only useful if a person can describe each group in one sentence. You will turn labels into sizes, averages in the original units, and a sentence that names what makes each group different from everyone else.

**Task.** `X` is a `(n, d)` array in **original units**, `labels` one label per row (any integers), `columns` the `d` column names. NumPy only.

- `profile(X, labels, columns)`: a list with one dict per cluster, in sorted label order: `{"cluster": label, "size": int, "share": size / n, "means": {column: mean}}`.
- `distinctive(X, labels, columns, top=2)`: a dict `{label: [(column, z), ...]}`. For each cluster and column, `z = (cluster_mean - overall_mean) / overall_std`, with the overall numbers taken over **all** rows (population std). Skip columns whose overall std is 0. Keep the `top` columns with the largest `abs(z)`, largest first; ties keep the column order. `z` is a Python float.
- `describe(X, labels, columns, top=2)`: one string per cluster, in sorted label order, exactly like
  `Segment 1 (25% of customers): basket high (+1.6 sd), age high (+1.4 sd)`
  The share uses `:.0%`, the word is `high` for `z > 0` and `low` otherwise, and `z` uses `:+.1f`.

**Why this is a piece of the project.** Part B, step 5 of the Customer Segments Audit: "a one-sentence description per segment from its feature means (in original units), and the segment sizes". These lines go straight into `report.md`.

**What if** you describe segments by their means in standardised units only? "Cluster 2 has visits of 1.3" means nothing to the director. Give means in naira and visits per month, and use the `z` only to decide which columns to mention.

**What if** a segment has 1% of the customers? Say so. A very small segment may be a handful of outliers, or data errors, rather than a type of customer. Check those rows before you name it.
