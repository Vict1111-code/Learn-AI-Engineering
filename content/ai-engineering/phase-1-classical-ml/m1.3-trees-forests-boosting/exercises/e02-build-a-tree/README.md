# E02. Grow a decision tree
**Scenario.** You now know how to find the best question for one feature. A tree repeats that on every feature, splits the data, and recurses on each side until it is pure or told to stop. Controlling when it stops is how you control overfitting.

**Task.** Implement `build_tree(X, y, max_depth, min_samples_leaf=1)` and `predict_tree(tree, X)`.

- A tree is a nested dict. A leaf is `{"leaf": label, "n": n_samples}` where `label` is the majority class (ties: smallest label). An internal node is `{"feature": j, "threshold": t, "left": ..., "right": ...}`; rows with `X[:, j] <= t` go left.
- At each node, find the best split over all features by Gini gain (try every feature, take the best gain; ties: smallest feature index, then smallest threshold).
- Stop and make a leaf when: `max_depth` is reached (root has depth 0), the node is pure, no split has gain above 1e-12, or every candidate split would leave fewer than `min_samples_leaf` samples on a side. Candidate splits that violate `min_samples_leaf` are skipped, not fatal.
- `predict_tree(tree, X)` returns an array of labels.

**A known blind spot.** Greedy splitting judges one question at a time. On XOR-style data (the label is 1 when exactly one of two features is high) no single question improves purity, so the tree stops at the root even though two questions together would be perfect. Your tests will document this; real forests and boosting reduce the problem but do not remove it.

**What if** `max_depth` is huge and `min_samples_leaf` is 1? The tree memorises the training set (training accuracy 1.0) and does badly on new data. The two stopping rules are your leash.
