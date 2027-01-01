---
id: c02
title: Collinearity, ridge and lasso
minutes: 55
---

## In plain words

Two traders share one market stall and always arrive together. At the end of the month, nobody can say who brought in the customers, so one gets praised for everything and the other blamed. A model has the same problem when two columns carry the same information: it cannot split the credit, and the weights swing wildly. Ridge is a rule that says "keep every share modest", so the credit is split fairly and stays stable. The one thing to remember: when features copy each other, gently shrink the weights instead of trusting them.

## Concept

When features are strongly correlated, least squares can no longer decide how to share credit between them. The fitted weights become huge, opposite in sign, and extremely sensitive to which rows you happened to sample. **Regularisation** fixes this by adding a penalty on the size of the weights: **ridge** (L2) shrinks them smoothly, **lasso** (L1) can push some exactly to zero. You pay a little bias on the training data and get much more stable weights and often better predictions on new data.

## Deep dive

**Why collinearity hurts.** Imagine distance recorded twice: once in kilometres and once in miles with tiny rounding differences. Any split of the effect between the two columns fits the data almost equally well, for example weights (3, 0) or (10, -6.9). Least squares picks one by chasing noise. The predictions stay fine, because the two columns move together, but the individual weights are meaningless and the model breaks if the columns ever stop moving together in production.

**Ridge.** Minimise squared error plus `alpha * sum(w^2)` over the feature weights. The larger `alpha`, the stronger the pull toward zero. With two copies of the same feature, ridge splits the weight evenly between them, which is the sensible answer. The closed form is `(A^T A + alpha*P) w = A^T y` where `P` is the identity with a zero in the intercept slot, because you do not want to penalise the average level of the target.

**Lasso.** Uses `alpha * sum(|w|)` instead. The absolute value has a corner at zero, so some weights land exactly on zero and the model doubles as a feature selector. It is useful when you believe only a few of many features matter, but with correlated features it tends to pick one arbitrarily.

**Scale first.** A penalty on weights depends on units: a feature measured in metres needs a tiny weight and a feature in kilometres needs a big one, so ridge would punish them unequally. Standardise features (mean 0, standard deviation 1, **fitted on training data only**) before ridge or lasso.

**Choosing alpha.** It is a hyperparameter: pick it by cross-validation on the training portion (Module 1.1), never on the test set. Scikit-learn's `RidgeCV` automates this. Too small and you are back to unstable least squares; too large and the model flattens toward the mean (underfitting).

**Regularisation is not a licence to ignore leakage or data quality.** It tames variance, not wrong labels.

**Other remedies.** Remove one of a redundant pair, combine them (their average), or collect data where they differ. Always ask why two features move together.

## Technical example

```python
import numpy as np
rng = np.random.default_rng(1)
n = 60

def sample():
    b = rng.normal(size=n)
    X = np.c_[b, b + rng.normal(0, 0.02, n)]      # two almost identical columns
    y = 3 * b + rng.normal(0, 0.5, n)
    return X, y

def fit(X, y, alpha):
    A = np.c_[np.ones(len(X)), X]
    P = np.eye(3) * alpha; P[0, 0] = 0
    return np.linalg.solve(A.T @ A + P, A.T @ y)

ols_w1 = [];  ridge_w1 = []
for _ in range(200):
    X, y = sample()
    ols_w1.append(fit(X, y, 1e-9)[1])
    ridge_w1.append(fit(X, y, 1.0)[1])
print(np.std(ols_w1).round(2), np.std(ridge_w1).round(2))   # 3.42 0.05
print(min(ols_w1).round(1), max(ols_w1).round(1))            # -8.8 11.0
```

Across 200 resamples the first weight under least squares swings between about -8.8 and 11.0 (standard deviation 3.42) even though the true total effect is always 3. Ridge keeps it steady (standard deviation 0.05). The *sum* of the two weights is equally stable in both, which is why predictions never revealed the problem.

## Real-life scenario

A property startup models monthly rent from floor area in square metres, floor area in square feet from a second data feed, and number of rooms. The least-squares model says "each extra square metre adds 40,000 naira and each extra square foot subtracts 12,000". A product manager reads this and asks whether bigger flats are cheaper per square foot. What if the team had checked the stability of coefficients across bootstrap samples? They would have seen the sign flipping and removed one column. Ridge would have produced a calmer, shared coefficient and avoided the confusing story.

## Common mistakes

- Interpreting individual coefficients when features are strongly correlated.
- Applying ridge or lasso without standardising features.
- Choosing alpha on the test set.
- Penalising the intercept.
- Assuming regularisation fixes leakage or bad labels.

## Check yourself

1. Why can a collinear model predict well and still have unreliable weights?
2. What if alpha is huge? Describe the model's behaviour and its training error.
3. When would you prefer lasso to ridge?
4. Why must the scaler be fitted on training rows only?
