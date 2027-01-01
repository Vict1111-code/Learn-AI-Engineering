# E07. When a near miss is not a full miss

**Scenario.** A hospital in Kigali asks two triage nurses to rate 500 incoming messages from 0 (routine) to 3 (emergency). Cohen's kappa from E01 treats "1 against 2" and "0 against 3" as the same kind of disagreement. For an ordered scale that is wrong: calling an emergency "routine" is far worse than calling it "urgent". **Weighted kappa** charges each disagreement by how far apart the two ratings are.

**Task.** Labels are whole numbers from `0` to `k - 1`. NumPy only.

- `confusion(a, b, k)`: a `(k, k)` float array, where cell `[i, j]` counts items rated `i` by the first person and `j` by the second. Raise `ValueError` if the lists are empty or of different lengths, if `k < 2`, or if a label is not a whole number (`int`, or a NumPy integer) in `0..k-1`.
- `weight_matrix(k, weights="quadratic")`: the cost of each cell. With `d = |i - j| / (k - 1)`, linear weights are `d` and quadratic weights are `d ** 2`. Raise `ValueError` for any other name.
- `weighted_kappa(a, b, k, weights="quadratic")`: with `O` the confusion table, `E` the table expected by chance (`outer(row_totals, column_totals) / n`) and `W` the weights, return `1 - sum(W * O) / sum(W * E)` as a Python float. If `sum(W * E)` is 0 (both used one and the same label for everything), return `1.0`.

With two labels, both weightings give the plain kappa of E01.

**Why this is a piece of the project.** Part A of the Support Ticket Label Audit reports kappa for each pair of workers. If your categories have an order, such as priority levels, report the weighted kappa next to the plain one, and say which disagreements it forgives.

**What if** you use plain kappa on an ordered scale? Two nurses who are always within one step of each other look as bad as two who disagree at random about everything. You would rewrite a guideline that works, and miss the one rule that causes the dangerous misses.

**What if** you always use quadratic weights? They forgive one-step misses a lot, so they can hide a steady one-step bias. Look at the confusion table too: a second person who is always one step higher needs a clearer rule, not a better number.
