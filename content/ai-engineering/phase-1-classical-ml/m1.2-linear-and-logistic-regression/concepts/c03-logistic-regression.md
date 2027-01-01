---
id: c03
title: "Logistic regression: probabilities for yes/no questions"
minutes: 60
---

## In plain words

A loan officer adds up points for good and bad signs: a steady salary adds points, missed payments take points away. A big total is a confident "yes", a very low total a confident "no", and a total near zero means "hard to say". Logistic regression does the same sum, then turns it into a chance between 0% and 100% with a smooth S-shaped curve. The one thing to remember: the weights add up on the log-odds scale, and only the S-curve turns that sum into a probability.

## Concept

**Logistic regression** answers yes/no questions with a probability. It computes the same kind of weighted sum as linear regression, called the **score** or **log-odds**, and passes it through the **sigmoid** function `1 / (1 + e^-z)`, which squeezes any number into the range 0 to 1. Despite its name it is a classifier, it is trained by minimising **log loss**, and it remains one of the most widely used models in industry because it is quick, stable and interpretable.

## Deep dive

**Why not linear regression for yes/no?** A straight line can predict 1.4 or -0.2, which are not probabilities, and squared error on 0/1 targets behaves badly. The sigmoid fixes the range, and log loss rewards honest probabilities.

**Log-odds.** If the probability of default is `p`, the odds are `p / (1 - p)`, and the log-odds is `log(p / (1 - p))`. Logistic regression assumes the log-odds are linear in the features: `log(p/(1-p)) = w0 + w1*x1 + ...`. A one-unit rise in `x1` adds `w1` to the log-odds, and so multiplies the odds by `e^w1`. For `w1 = 0.69`, the odds roughly double (`e^0.69 = 1.99`). Starting from probability 0.119 (log-odds -2), adding 0.69 gives about 0.212, not 0.238: the probability does not double, the *odds* do. This distinction is the most common source of misreading.

**Log loss.** For one row with true label `y` (0 or 1) and predicted probability `p`, the loss is `-(y*log(p) + (1-y)*log(1-p))`. A confident wrong answer (`p = 0.99` when `y = 0`) costs about 4.6, while an unsure one (`p = 0.5`) costs 0.69. The average over rows is what training minimises. Compare with the all-0.5 predictor's loss of 0.693: any useful model must come in below that, and below the loss of simply predicting the base rate.

**Fitting.** There is no closed form, so use gradient descent. The gradient of the mean loss is just `A^T (p - y) / n`: the prediction error times the features, the same shape as for linear regression. You wrote that loop in Phase 0; here it gets a sigmoid. Standardise features, keep the intercept out of the penalty, and add an L2 term to prevent runaway weights.

**Separable data.** If a feature perfectly splits the classes, the unregularised weights grow without bound. L2 regularisation keeps them finite. In scikit-learn, `LogisticRegression` applies L2 regularisation by default for this reason (strength is set by `C`, the inverse of the penalty).

**Decision rule.** The model outputs a probability. Turning it into a yes/no decision needs a threshold, which is a business choice (next lesson).

**Numerical care.** Compute the sigmoid in a way that avoids overflow for large negative or positive scores, and clip probabilities before taking logs.

## Technical example

```python
import numpy as np

def sigmoid(z):
    z = np.asarray(z, float); out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1 / (1 + np.exp(-z[pos]))
    e = np.exp(z[~pos]); out[~pos] = e / (1 + e)
    return out

z = -2.0
print(round(float(sigmoid(z)), 3))              # 0.119  probability at log-odds -2
print(round(float(sigmoid(z + 0.69)), 3))       # 0.212  after adding 0.69
odds = lambda p: p / (1 - p)
print(round(odds(sigmoid(z + 0.69)) / odds(sigmoid(z)), 2))   # 1.99  odds ratio
```

The probability moved from 11.9% to 21.2% while the odds nearly doubled. Both statements are true, and mixing them up leads to wrong claims in reports.

## Real-life scenario

A lender's model says each missed repayment last year has coefficient 0.69. A slide reads "each missed repayment doubles default risk". A risk officer rejects every applicant with two misses, assuming risk quadruples from a base of 12%, which would be 48%. What if she had computed it? Two misses multiply the odds by about four: odds go from 0.135 to 0.54, probability from 12% to 35%. Still high, and worth a closer look, but not a certain default, and rejecting these applicants wholesale throws away a lot of good customers.

## Common mistakes

- Reading odds ratios as probability ratios.
- Using accuracy on imbalanced data to judge the model.
- Unscaled features with a penalty, or a penalised intercept.
- Treating 0.5 as a law of nature.
- Forgetting to clip probabilities before computing log loss.

## Check yourself

1. Convert a probability of 0.2 to odds and to log-odds.
2. A coefficient is -0.5. By what factor do the odds change per unit increase?
3. What if one feature perfectly separates the classes and you use no regularisation? Predict the weights.
4. Why is log loss better than accuracy for training?
