---
id: c01
title: "Decision trees: asking the best question first"
minutes: 55
---

## In plain words

Think of the game where one person thinks of an animal and the other asks yes or no questions: "Does it fly? Is it bigger than a goat?" Good players ask the question that splits the remaining choices most cleanly. A decision tree plays that game with data, choosing the question that best separates the yes cases from the no cases, again and again. If you let it ask too many questions, it starts memorising the quirks of the past. The one thing to remember: a few good questions generalise; a hundred questions memorise.

## Concept

A **decision tree** predicts by asking a chain of yes/no questions about the features, such as "is the applicant's income above 120,000?", until it reaches a leaf that holds a prediction. It learns the questions itself: at every step it picks the feature and threshold that make the two resulting groups as *pure* as possible. Trees need no feature scaling, handle mixed units and interactions naturally, and can be read like a flowchart. Their weakness is that an unrestricted tree memorises noise.

## Deep dive

**Impurity.** A group is pure when it holds only one class. **Gini impurity** is `1 - sum(p_k^2)` over the class shares `p_k`; it is 0 for a pure group and 0.5 for a 50/50 split of two classes. **Entropy** is `-sum(p_k * log2 p_k)`, 0 for pure and 1 for 50/50. The two almost always choose the same splits; scikit-learn uses Gini by default.

**Choosing a split.** For one numeric feature, sort the values, take the midpoint between each pair of neighbouring distinct values as a candidate threshold, and compute the *impurity decrease*: the parent's impurity minus the size-weighted impurity of the left and right groups. Repeat for every feature and keep the best. You write this in Exercise E01.

**Growing the tree.** Apply the same step to each side, recursively, until a stopping rule fires: maximum depth reached, group is pure, too few samples to split, or no split improves purity. A leaf predicts the majority class (or, for regression, the mean of its targets). Exercise E02 builds the whole thing.

**Greedy means short-sighted.** Each split is judged alone. On data like XOR (the label is 1 when exactly one of two features is high) no single question improves purity, so a greedy tree can stop at the root even though two questions together would be perfect. Trees find interactions that show up *after* a useful first split, but not ones that are invisible until two features are combined.

**Overfitting is the default.** With no limits a tree keeps splitting until every training row sits in a pure leaf, which for noisy labels means one leaf per quirk. Control it with `max_depth`, `min_samples_leaf`, or pruning. Treat these as hyperparameters chosen by cross-validation (Module 1.1).

**Strengths.** No scaling, tolerates monotone feature transformations, handles interactions and non-linear effects, readable. **Weaknesses.** Unstable (small data changes give different trees), axis-aligned boundaries only, cannot extrapolate beyond the training range (lesson four).

## Technical example

```python
import numpy as np
from sklearn.tree import DecisionTreeClassifier

rng = np.random.default_rng(0)
n = 1200
X = rng.normal(size=(n, 4))
signal = (X[:, 0] > 0.3) & (X[:, 1] < 0.5)                  # a rule with an interaction
y = (signal ^ (rng.random(n) < 0.12)).astype(int)            # 12% of labels flipped (noise)
Xtr, Xte, ytr, yte = X[:800], X[800:], y[:800], y[800:]

for depth in (1, 2, 4, 8, None):
    t = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(Xtr, ytr)
    print(depth, round(t.score(Xtr, ytr), 3), round(t.score(Xte, yte), 3), t.get_n_leaves())
```

Running it prints (depth, train accuracy, test accuracy, number of leaves):

```text
1 0.802 0.762 2
2 0.882 0.845 4
4 0.889 0.843 12
8 0.92 0.83 42
None 1.0 0.787 131
```

The labels were generated from a simple rule with 12% of them flipped, so the best achievable accuracy is about 0.88. Depth 2 gets there on the test set (0.845). The unrestricted tree has 131 leaves, scores 1.0 on its own training rows and only 0.787 on new rows: it has memorised the flipped labels.

## Real-life scenario

A telecom analyst builds a churn tree with no depth limit and shows the 131-leaf diagram to the retention team as "what the data says". Rules like "customers with 3 support calls, tenure 17 months and spend between 4,210 and 4,260 naira churn" appear in it; they are noise. What if the team had limited the tree to depth 3 and required 30 customers per leaf? They would have got a handful of rules a manager can read and act on ("short tenure plus recent price rise"), and a test score as good or better.

## Common mistakes

- Reporting training accuracy of an unrestricted tree.
- Reading deep-tree leaves as business rules.
- Expecting scaling to matter (it does not) or expecting extrapolation to work (it does not).
- Using a tree where the signal is a smooth linear trend across many features.
- Forgetting that `min_samples_leaf` is often a better control than `max_depth`.

## Check yourself

1. A group has 90 negatives and 10 positives. What is its Gini impurity?
2. Why does the tree use midpoints between distinct values as candidate thresholds?
3. What if two features are individually useless but jointly decisive (XOR)? Predict what a greedy tree does.
4. Training accuracy is 1.0 and test accuracy 0.79. Name two settings you would change.
