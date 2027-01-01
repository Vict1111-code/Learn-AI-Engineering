---
id: c04
title: Overfitting, underfitting and cross-validation
minutes: 55
---

## In plain words

A student who memorises last year's past questions word for word can score 100% on them and still fail this year's exam. That is overfitting. A student who only learned the chapter titles fails both; that is underfitting. To know which student you have, you test them on several different sets of questions, not one lucky set. The one thing to remember: judge a model on many unseen slices of data, and look at how much its score moves.

## Concept

**Overfitting** means the model memorised quirks of the training data and does worse on new data. **Underfitting** means it is too simple to capture the real pattern, so it does poorly everywhere. You detect both by comparing error on training data with error on data the model has not seen. **Cross-validation** repeats that comparison across several splits so that one lucky or unlucky split does not decide your conclusion.

## Deep dive

**The tension.** More flexible models fit training data better, always. Past some point the extra flexibility fits noise. The training error keeps falling while the validation error turns upward. That divergence is the signature of overfitting. The Google Machine Learning Crash Course describes the same picture with loss curves.

**Diagnosing from two numbers.**

- Training error high, validation error high: *underfitting*. Use a richer model or better features.
- Training error low, validation error much higher: *overfitting*. Use more data, a simpler model, regularisation, or fewer features.
- Both low and close: good. Both high but close: you may be near the limit of what the data can say.

**Why one split is not enough.** A single 80/20 split depends on which rows landed in the test set. With few rows, that choice moves the score noticeably.

**k-fold cross-validation.** Shuffle the rows, cut them into *k* roughly equal folds, and for each fold train on the other k-1 and score on the held-out one. Report the mean and the standard deviation. Use k = 5 or 10 as a default. Use *stratified* k-fold for imbalanced classes, *group* k-fold when rows share an owner, and *time-series* splits for forecasting.

**What the spread tells you.** A mean of 0.82 with std 0.01 is a stable estimate. A mean of 0.82 with std 0.07 says the model's quality depends heavily on which customers it sees, which is useful to know before promising anything.

**Leakage inside cross-validation.** Every fitted step belongs inside the fold, which is why pipelines matter. Cross-validating after selecting features on all labels (the example in concept two) produces a confident, wrong answer.

**Do not tune on the test set.** Cross-validate on the training portion to choose a model, then evaluate the single chosen model on the untouched test set once.

## Technical example

```python
import numpy as np
rng = np.random.default_rng(0)
x = np.sort(rng.uniform(0, 1, 30))
f = lambda t: np.sin(2 * np.pi * t)
y = f(x) + rng.normal(0, 0.25, 30)               # 30 noisy training points
xt = rng.uniform(0, 1, 500); yt = f(xt) + rng.normal(0, 0.25, 500)

for degree in (1, 3, 12):
    c = np.polyfit(x, y, degree)
    tr = np.mean((np.polyval(c, x) - y) ** 2)
    te = np.mean((np.polyval(c, xt) - yt) ** 2)
    print(degree, round(tr, 3), round(te, 3))
# 1   0.263  0.290   underfit: both high
# 3   0.107  0.095   good: both low and close
# 12  0.071  41.156  overfit: train looks best, test is a disaster
```

The degree-12 curve has the lowest training error of the three and by far the worst test error. Choosing a model by training error would pick exactly the wrong one.

## Real-life scenario

A small lender has 600 labelled loan histories. One 80/20 split gives 83% accuracy and the team promises 83% to the board. Re-splitting with 30 different seeds on a similar synthetic dataset gives scores from about 77% to 88%. What if the board had been told "83%" and the first production month showed 78%? Trust is lost over what was only sampling noise. A 5-fold cross-validation reported as "81% plus or minus 4" would have set the right expectation, and exercise E04 is that report's engine.

## Common mistakes

- Choosing the model with the lowest training error.
- Reporting a single split's score as the truth.
- Reporting the mean without the spread.
- Using ordinary k-fold on grouped or time-ordered data.
- Fitting preprocessing outside the cross-validation loop.

## Check yourself

1. Training accuracy is 99% and validation is 74%. Diagnose it and name two fixes.
2. Why does the degree-12 polynomial look best on training data?
3. What if k equals the number of rows? Describe the cost and a risk.
4. How would you cross-validate a model that forecasts weekly sales?
