---
id: c03
title: "Baselines: the model to beat"
minutes: 45
---

## In plain words

Imagine a weather forecaster in a dry season town who says "no rain tomorrow" every single day. She will be right most of the time without knowing anything about weather. Any real forecaster must beat her, or they are not adding anything. A baseline is that lazy forecaster: the simplest guess you can make. The one thing to remember: always ask what doing nothing clever would score, and put that number next to your model's.

## Concept

A **baseline** is the simplest sensible predictor you can build, and its score is the floor any real model must clear. Baselines tell you whether a result is impressive or empty, they expose imbalanced data, and they often turn out to be good enough to ship while you learn more. Every project report should state the baseline next to the model.

## Deep dive

**Classification baselines.** Predicting the most frequent class ignores the inputs entirely, yet it scores the class share. With 12% churners, "nobody will churn" is 88% accurate and catches zero churners. scikit-learn calls this `DummyClassifier(strategy="most_frequent")` and also offers stratified random guessing and constant predictions, which are useful when you care about a minority class.

**Regression baselines.** Predicting the training *mean* minimises squared error; predicting the training *median* minimises absolute error and shrugs off outliers. If a few huge orders inflate the mean, the median baseline is far more honest. scikit-learn's `DummyRegressor` offers both.

**Heuristic baselines.** Often the real competitor is a rule people already use: "customers who have not topped up in 30 days will churn", or "tomorrow's sales equal last week's same day". A model must beat the rule people will otherwise keep using, not just a constant.

**Metrics that see through the baseline.** Accuracy rewards the majority class. For imbalanced problems, look at precision, recall and the confusion matrix (Module 1.4). The baseline for those metrics is also computed, and "nobody churns" gets recall of zero.

**Improvement, not just score.** Report the gain over baseline and whether it is bigger than the noise. If cross-validation scores vary by 3 points and the model beats the baseline by 1, you have not shown anything.

**Baselines drive decisions.** If the baseline is already acceptable, the cheapest solution wins. If a complex model barely beats a rule, the maintenance cost may not be worth it.

## Technical example

```python
import numpy as np
y_train = np.array([0]*88 + [1]*12)
y_test  = np.array([0]*22 + [1]*3)

majority = np.bincount(y_train).argmax()          # 0
pred = np.full(len(y_test), majority)
print("accuracy:", (pred == y_test).mean())        # 0.88
print("churners caught:", ((pred == 1) & (y_test == 1)).sum())  # 0

orders = np.array([100, 110, 105, 95, 10_000])    # one huge outlier
print("mean:", orders.mean(), "median:", np.median(orders))  # 2082.0 and 105.0
```

The first block shows an 88% accurate model that catches nobody. The second shows why the mean is a bad baseline once a single outlier exists: it predicts 2,082 for an order that is almost always about 100.

## Real-life scenario

A grocery wholesaler forecasts daily demand for tomato baskets. The data scientist builds a neural network with a mean error of 14 baskets and presents it proudly. The operations manager says: "I just order what we sold the same day last week." That rule has an error of 15 baskets. What if the team had measured it first? They would have known that the neural network's one-basket advantage needs to justify servers, monitoring and an on-call engineer, and they might have spent the effort on promotions data instead, which actually moves demand.

## Common mistakes

- Reporting a model score with no baseline.
- Using accuracy on imbalanced data.
- Using the mean when outliers exist.
- Computing the baseline on the test labels instead of the training labels, which leaks.
- Comparing with a baseline that nobody would use in practice.

## Check yourself

1. A fraud dataset is 0.5% fraud. What accuracy does the majority baseline get, and why is that useless?
2. When would you choose the median baseline over the mean?
3. What if your model beats the baseline by 0.5 points and cross-validation std is 2 points? What do you conclude?
4. Name a realistic heuristic baseline for predicting whether a user opens an email.
