---
id: c04
title: Choosing a tabular model, and two traps
minutes: 55
---

## In plain words

Choosing a model is like choosing a vehicle for a route: test each one on the same road, at the same time, and pick the simplest that does the job. Tree models have two blind spots worth knowing. They can only repeat prices they have already seen, like a trader who refuses to quote above last year's highest price. And their own list of "most important columns" favours columns with many different values, even meaningless ones like ID numbers. The one thing to remember: compare fairly, and never trust a tree outside its training range or its importance list without a check.

## Concept

Trees, forests and boosting are powerful, but a good engineer picks a model with evidence, not habit, and knows where tree models mislead. This lesson gives a simple comparison protocol and two traps that catch experienced people: tree models **cannot extrapolate** beyond the range of their training data, and their built-in **impurity feature importance is biased** toward features with many distinct values.

## Deep dive

**A comparison protocol.** (1) Fix the split and the metric first. (2) Compute the baselines (Module 1.1). (3) Fit a regularised linear or logistic model, which is fast and a strong reference. (4) Fit a depth-limited tree to see what a human-readable rule set looks like. (5) Fit a random forest with sensible defaults. (6) Fit a gradient boosted model with early stopping. (7) Compare all on the *same* cross-validation folds, report mean and spread, and pick the simplest model that is within noise of the best. (8) Evaluate that one model once on the untouched test set. The simplest-within-noise rule saves maintenance cost.

**When linear wins.** If the true relationship is a smooth trend, a linear model with the right features beats trees with far less data and extrapolates sensibly. If there are few rows, or many features and few rows, regularised linear models are hard to beat.

**When trees win.** Thresholds, interactions, mixed feature types, missing values, and features on different scales: the usual condition of business data.

**Trap 1: no extrapolation.** A tree predicts the average of the training rows in a leaf. Outside the range seen in training, it keeps predicting the value of the nearest edge leaf. If tomorrow's inputs can be larger than anything in the past (prices, inflation, traffic, a growing customer base), a tree-based model will under-predict, and no tuning fixes it. Remedies: use a linear model or a hybrid (linear trend plus trees on the residual), predict a ratio instead of a level, or retrain often and monitor input ranges.

**Trap 2: biased importance.** Impurity-based importance adds up how much each feature reduced impurity across all splits in training. A feature with many distinct values (an ID, a timestamp, a continuous noise column) offers many chances to split and can look important by chance, particularly in deep trees that memorise. *Permutation importance* measures how much the held-out score drops when one feature's values are shuffled, which reflects usefulness on unseen data. It can still be misleading when features are correlated (shuffling one leaves its twin to compensate), so read it alongside domain sense.

**Never ship on importance alone.** Importance describes the model, not the world. Do not tell a manager "support calls cause churn" because a model uses that feature.

## Technical example

Extrapolation first. Train on `x` between 0 and 10 where the truth is `y = 2x`, and test on `x` between 10 and 20:

```python
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

rng = np.random.default_rng(0)
x_tr = rng.uniform(0, 10, 300).reshape(-1, 1)
y_tr = 2 * x_tr[:, 0] + rng.normal(0, 0.5, 300)
x_te = np.linspace(10, 20, 100).reshape(-1, 1)
y_te = 2 * x_te[:, 0]

lin = LinearRegression().fit(x_tr, y_tr)
rf = RandomForestRegressor(n_estimators=100, random_state=0).fit(x_tr, y_tr)
mae = lambda m: round(float(np.mean(np.abs(m.predict(x_te) - y_te))), 2)
print("linear MAE beyond range", mae(lin))
print("forest MAE beyond range", mae(rf))
print("forest prediction at x=20:", round(float(rf.predict([[20.0]])[0]), 2), "(truth 40)")
```

```text
linear MAE beyond range 0.05
forest MAE beyond range 10.22
forest prediction at x=20: 19.78 (truth 40)
```

The linear model is almost perfect outside the training range; the forest is stuck near the largest value it ever saw (about 20) and is off by 10 on average. Now importance, with one real signal and one ID-like column of 1,000 distinct random values:

```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance

rng = np.random.default_rng(0)
n = 1500
signal = rng.normal(size=n)
noise_id = rng.integers(0, 1000, n).astype(float)          # looks like an ID: 1000 distinct values
y = ((signal + rng.normal(0, 1.0, n)) > 0).astype(int)
X = np.c_[signal, noise_id]
Xtr, Xte, ytr, yte = X[:1000], X[1000:], y[:1000], y[1000:]

rf = RandomForestClassifier(n_estimators=200, random_state=0, n_jobs=1).fit(Xtr, ytr)
print("impurity importance  (signal, id):", rf.feature_importances_.round(2).tolist())
pi = permutation_importance(rf, Xte, yte, n_repeats=20, random_state=0)
print("permutation on test  (signal, id):", pi.importances_mean.round(3).tolist())
print("train acc", round(rf.score(Xtr, ytr), 3), "test acc", round(rf.score(Xte, yte), 3))
```

```text
impurity importance  (signal, id): [0.67, 0.33]
permutation on test  (signal, id): [0.208, -0.013]
train acc 1.0 test acc 0.708
```

Impurity importance gives the random ID a third of the credit. Permutation importance on held-out data says it is worth nothing (a tiny negative number, which is noise), and the real signal is worth about 21 points of accuracy. The forest also scores 1.0 on its training rows but 0.708 on new rows, a reminder to look at both.

## Real-life scenario

A fuel distributor forecasts weekly demand with a random forest trained on three years of data during which demand never exceeded 80,000 litres. A new contract pushes weekly demand to 120,000 litres. What if nobody checked the input range? The forecast caps out near 80,000, the depot under-orders for months, and the post-mortem finds nothing "wrong" with the model; its tests were all inside the old range. A simple guard that raises an alert when inputs leave the training range, and a linear trend term, would have caught it in the first week.

## Common mistakes

- Picking the most complex model by default.
- Comparing models on different splits or metrics.
- Relying on impurity importance, especially with ID-like or high-cardinality columns.
- Forecasting growing quantities with a pure tree model.
- Reading feature importance as a causal statement.

## Check yourself

1. Why does a forest predict about 20 at x = 20 when it was trained on x up to 10 with y = 2x?
2. Why does a random ID column get impurity importance?
3. What if two features are copies of each other? What would permutation importance show for each?
4. Write the comparison protocol in your own words, in five lines or fewer.
