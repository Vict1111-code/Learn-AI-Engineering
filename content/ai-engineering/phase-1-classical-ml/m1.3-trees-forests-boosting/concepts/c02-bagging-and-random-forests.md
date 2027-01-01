---
id: c02
title: Bagging and random forests
minutes: 55
---

## In plain words

Ask one market woman to guess the weight of a goat and she may be far off. Ask two hundred people, each of whom saw a slightly different set of goats, and the average guess is usually very close. A random forest is that crowd: many trees, each trained on a slightly different sample of the data and allowed to look at different columns, and then they vote. The one thing to remember: many different, imperfect trees voting together beat one clever tree.

## Concept

A single tree is unstable: change a few training rows and the whole shape can change. **Bagging** (bootstrap aggregating) fixes that by training many trees, each on a different bootstrap sample of the rows (drawn with replacement), and averaging or voting their predictions. A **random forest** adds a second source of randomness: at each split a tree may only consider a random subset of the features, which makes the trees less alike and the average more useful. Forests are strong, forgiving defaults for tabular data.

## Deep dive

**Bootstrap samples.** From `n` rows, draw `n` rows *with replacement*. Some rows appear several times and, on average, about 36.8% (that is `1/e`) are never drawn. Each tree therefore sees a slightly different dataset. Exercise E03 draws these samples with a fixed seed.

**Why averaging helps.** Each deep tree has low bias (it can fit almost anything) and high variance (it moves a lot with the data). Averaging many trees whose errors are not perfectly correlated cancels much of that variance and leaves the low bias. The less correlated the trees, the bigger the gain, which is why random forests also restrict the features available at each split.

**Out-of-bag (OOB) estimate.** The rows a tree did not see are a free test set for that tree. For each row, collect the votes of only those trees that left it out, and compare with the truth. The result is an honest estimate of generalisation without a separate validation split. It is useful but not a substitute for a final untouched test set, and it must not be used if rows are grouped (the same customer in and out of bag leaks).

**Key settings.** `n_estimators` (more is rarely worse, only slower; 200 to 500 is typical), `max_features` (how many features each split may consider; fewer means more diverse trees), `min_samples_leaf` (smooths predictions, often the most useful control), `max_depth` (usually left open for forests because averaging handles the variance).

**What forests do not fix.** They cannot extrapolate beyond the training range, they do not remove leakage, they can be large and slow to serve, and they are harder to explain than one tree. Their class probabilities are often not well calibrated, so check before using them for cost-based thresholds (Module 1.4).

**Feature importance.** Forests report how much each feature reduced impurity. That number is biased in ways lesson four explains; prefer permutation importance on held-out data.

## Technical example

```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier

def make(seed, n=1200):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 6))
    s = ((X[:, 0] > 0.3) & (X[:, 1] < 0.5)) | (X[:, 2] > 1.2)
    y = (s ^ (r.random(n) < 0.12)).astype(int)
    return X, y

tree_acc, forest_acc = [], []
for seed in range(15):
    X, y = make(seed)
    tree = DecisionTreeClassifier(random_state=0).fit(X[:800], y[:800])
    forest = RandomForestClassifier(n_estimators=200, random_state=0, n_jobs=1).fit(X[:800], y[:800])
    tree_acc.append(tree.score(X[800:], y[800:]))
    forest_acc.append(forest.score(X[800:], y[800:]))
print("tree   mean", round(np.mean(tree_acc), 3), "std", round(np.std(tree_acc), 3))
print("forest mean", round(np.mean(forest_acc), 3), "std", round(np.std(forest_acc), 3))

X, y = make(0)
oob = RandomForestClassifier(n_estimators=200, oob_score=True, random_state=0, n_jobs=1).fit(X[:800], y[:800])
print("oob", round(oob.oob_score_, 3), "test", round(oob.score(X[800:], y[800:]), 3))
```

Running it prints:

```text
tree   mean 0.776 std 0.023
forest mean 0.869 std 0.021
oob 0.874 test 0.887
```

Across 15 freshly generated datasets of 1,200 rows with 12% flipped labels, the single unrestricted tree averages 0.776 test accuracy and the 200-tree forest averages 0.869, a gain of about nine points. The *spread* between datasets is similar (0.023 and 0.021), so do not expect a forest to be dramatically steadier from dataset to dataset; its gain here is mainly a better average. On the first dataset the out-of-bag score (0.874) lands close to the true test score (0.887) without ever using the test rows.

## Real-life scenario

A lender's single decision tree scores 78% on validation one week and 72% the next after a data refresh, and the credit committee stops trusting it. The team replaces it with a forest of 300 trees and sets `min_samples_leaf` to 5. What if they had kept the single tree and "fixed" it by hand each week? Every refresh would have produced a different set of rules, and nobody could say which version was right. The forest's predictions change less when a few rows change, and its OOB score gives a running health check at no extra data cost.

## Common mistakes

- Treating more trees as overfitting (it is not; depth and leaf size are the real controls).
- Using OOB scores when rows share an owner.
- Reading impurity importances as causal.
- Using a forest where the relationship is a smooth trend that needs extrapolation.
- Forgetting to fix `random_state` when comparing models.

## Check yourself

1. About what share of rows is out-of-bag for each tree, and why?
2. Why does restricting features at each split improve a forest?
3. What if the same customer appears in many rows and you use OOB scoring? Describe the leak.
4. The forest's OOB score is 0.874 and the test score 0.887. Is that a problem? Why or why not?
