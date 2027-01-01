---
id: c01
title: Linear regression and least squares
minutes: 55
---

## In plain words

A bus driver in Lagos knows that a trip takes about ten minutes to start, plus a few minutes for every kilometre and every stop. That rule of thumb is a straight-line model: a starting amount plus a little for each thing. Linear regression finds the best starting amount and the best "little for each thing" from past trips. Then you check where the rule is wrong, because a rule can be right on average and still be late every rush hour. The one thing to remember: fit the line, then look at the mistakes it makes.

## Concept

**Linear regression** predicts a number as a weighted sum of features plus an intercept: `prediction = w0 + w1*x1 + w2*x2 + ...`. **Least squares** chooses the weights that make the sum of squared errors on the training rows as small as possible. It is the oldest model in this course and still the first one a good engineer tries, because it is fast, stable, easy to explain to a manager and a strong baseline for anything fancier.

## Deep dive

**The model in matrix form.** Put a column of ones in front of the feature matrix `X` to get `A`. Then predictions are `A @ w`, the residuals are `y - A @ w`, and least squares minimises `||y - A w||^2`. In Phase 0 you fitted a single slope and intercept with gradient descent. With many features the same problem has an exact solution, the *normal equations* `(A^T A) w = A^T y`. In practice you call `np.linalg.lstsq` or scikit-learn's `LinearRegression`, which solve it in a numerically safer way than inverting `A^T A`. The scikit-learn user guide describes the same objective as minimising the residual sum of squares.

**Reading the coefficients.** `w1` is the change in the prediction when `x1` rises by one unit *while the other features stay fixed*. That last clause matters. If distance and number of stops move together, the model cannot separate their effects cleanly, and individual weights become unreliable even when predictions are fine (next lesson).

**R-squared.** R2 compares your squared error to the error of always predicting the mean: `1 - SS_res / SS_tot`. A value of 0 means "no better than the mean", 1 means perfect, and it can be negative on new data when your model is worse than the mean. R2 is a summary, not a certificate. It says nothing about whether the straight-line assumption is right.

**Residuals tell the truth.** Plot residuals against each feature and against the prediction. Random scatter around zero is healthy. A curve, a funnel (errors growing with the value) or a few giant points means the model is missing structure or outliers dominate. Squared error punishes big misses heavily, so one wild row can drag the whole line toward it.

**Features need to be on a sensible scale for regularisation and gradient methods, not for plain least squares.** The exact solution does not care about units, but you will standardise anyway in the next lesson.

**Extrapolation.** The line keeps going forever. A delivery model trained on 1 to 40 km has no evidence about 400 km but will happily produce a number.

**Honest evaluation.** Fit on training rows, report MAE (average absolute error, in the units of the target) and R2 on held-out rows, and compare with the median baseline from Module 1.1.

## Technical example

```python
import numpy as np
rng = np.random.default_rng(1)
x = np.linspace(0, 10, 50)
y = x**2 / 3 + rng.normal(0, 1, 50)          # the truth is a curve

A = np.c_[np.ones(50), x]
w = np.linalg.lstsq(A, y, rcond=None)[0]     # straight line anyway
pred = A @ w
r2 = 1 - ((y - pred)**2).sum() / ((y - y.mean())**2).sum()
res = y - pred
print(round(r2, 3))                                            # 0.922
print(res[:17].mean().round(2), res[17:34].mean().round(2), res[34:].mean().round(2))
# 1.3  -2.6  1.38 : positive, negative, positive
```

R2 of 0.922 sounds excellent. The residual pattern (too low at both ends, too high in the middle) shows the model is systematically wrong in a way R2 hides.

## Real-life scenario

A courier firm in Port Harcourt fits delivery time on distance, stops and weight, and gets R2 = 0.93. Dispatchers start quoting customers with it. Within a week, quotes for short city trips are consistently too long and quotes for long inter-city runs too short. What if they had looked at residuals first? The curve (traffic dominates short trips, highway speed dominates long ones) was visible in a single plot. A simple fix, adding distance squared as a feature or fitting separate models for city and highway, would have removed the bias.

## Common mistakes

- Trusting R2 without looking at residuals.
- Reading a coefficient as a cause rather than "association, holding the others fixed".
- Extrapolating far outside the training range.
- Evaluating on the rows used to fit.
- Letting one outlier steer the line without checking.

## Check yourself

1. What does the intercept mean for a model of delivery time on distance?
2. Training R2 is 0.95 and held-out R2 is 0.40. What do you suspect?
3. What if the true relationship is a curve and you only fit a line? Describe two symptoms you would see.
4. Why is `np.linalg.lstsq` preferred over `np.linalg.inv(A.T @ A) @ A.T @ y`?
