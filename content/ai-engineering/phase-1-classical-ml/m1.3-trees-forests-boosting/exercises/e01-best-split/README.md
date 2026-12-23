# E01. Where should the tree ask its question?
**Scenario.** A lender's rule book says "decline if the applicant has missed 2 or more payments". A decision tree discovers rules like this by trying every possible threshold on a feature and keeping the one that makes the two sides purest.

**Task.** Implement:

- `gini(y)`: Gini impurity `1 - sum(p_k^2)` over class shares. An empty array has impurity `0.0`.
- `entropy(y)`: `-sum(p_k * log2(p_k))` over classes with `p_k > 0`. Empty array: `0.0`.
- `best_split(x, y)`: for one numeric feature `x` and integer labels `y`, try a threshold halfway between each pair of neighbouring **distinct** sorted values. Samples with `x <= threshold` go left. The score is the impurity decrease `gini(y) - (n_left/n * gini(left) + n_right/n * gini(right))`. Return `(threshold, gain)` for the best split. On ties choose the **smallest** threshold. If `x` has fewer than 2 distinct values, return `(None, 0.0)`.

**What if** you also allowed a threshold equal to a data value? It would put identical `x` values on different sides, so the rule could not be applied to a new row with that same value consistently. Midpoints between distinct values avoid that.
