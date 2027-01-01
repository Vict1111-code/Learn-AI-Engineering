---
id: c02
title: "Calibration: when a score is a probability"
minutes: 55
---

## In plain words

If a weather app says "80% chance of rain" on ten days, it should rain on about eight of them. If it rains on only five, the app ranks days well but its numbers are wrong, and you carry an umbrella for nothing. A model's probabilities work the same way. Calibration checks whether "0.8" really means eight out of ten, and fixes the numbers when it does not. The one thing to remember: a good ranking and honest probabilities are two different qualities, and money decisions need the second.

## Concept

A model that says "0.8" may mean "rank this one high" or it may mean "four out of five of cases like this are positive". Those are different promises. A score is **calibrated** when, among all rows scored about 0.8, about 80% really are positive. Ranking metrics such as ROC AUC cannot see calibration at all, but any decision that multiplies a probability by a cost, such as pricing a loan, setting a reserve or choosing a treatment, depends on it. This lesson shows how to measure calibration, how to repair it, and why you should usually check it before you ship a probability.

## Deep dive

**Brier score.** The mean of `(p - y)^2`, where `y` is 0 or 1. It is a proper scoring rule, meaning it is minimised only by reporting your true beliefs, so it rewards both ranking and calibration. Lower is better, and always predicting the base rate sets a reference. Exercise E03 starts with it.

**Reliability table and curve.** Sort the predictions into equal-width bins (0 to 0.1, 0.1 to 0.2 and so on). In each bin compare the *mean predicted probability* with the *fraction of rows that were really positive*. If the two match in every bin the model is calibrated. Plotted, the points lie on the diagonal. Points below the diagonal at the high end mean the model is overconfident there.

**Expected calibration error (ECE).** The size-weighted average of the gaps between predicted and observed rates across bins. It is a single, readable number ("on average the stated probability is off by 2 points"), though it depends on the bin choice and is noisy when bins are small, so show the table beside it.

**Who is miscalibrated?** Logistic regression is usually close to calibrated because it is fitted to log loss. Boosted trees run for many rounds tend to be *overconfident*: they push scores toward 0 and 1. Random forests tend to be *underconfident* at the extremes because averaging pulls scores toward the middle. Naive Bayes is often very overconfident. These are tendencies, so always measure.

**Repairing calibration.** Fit a small mapping from raw score to probability on data the model did not train on. **Isotonic regression** learns a free-form increasing step function and needs a few thousand rows. **Platt scaling** fits a logistic curve to the score and works with less data. In scikit-learn, `CalibratedClassifierCV` does this with cross-validation. The mapping is monotone, so it does not change the order much and AUC barely moves.

**Calibrate on separate data.** Fit the calibrator on rows the base model did not train on (cross-validation does this for you), and report calibration on yet another test set. Calibrating and scoring on the same rows hides overfitting.

## Technical example

```python
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import roc_auc_score

def make(n, seed):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 5))
    p = 1 / (1 + np.exp(-(1.5 * X[:, 0] - X[:, 1] + 0.8 * X[:, 2] * X[:, 3])))
    return X, (r.random(n) < p).astype(int)

Xtr, ytr = make(3000, 1)
Xte, yte = make(6000, 3)

def brier(y, p): return float(np.mean((p - y) ** 2))
def ece(y, p, bins=10):
    idx = np.minimum((p * bins).astype(int), bins - 1)
    return float(sum((idx == b).mean() * abs(y[idx == b].mean() - p[idx == b].mean())
                     for b in range(bins) if (idx == b).any()))

def boosted():
    return HistGradientBoostingClassifier(max_iter=400, learning_rate=0.2, early_stopping=False, random_state=0)

raw = boosted().fit(Xtr, ytr)
iso = CalibratedClassifierCV(boosted(), method="isotonic", cv=5).fit(Xtr, ytr)
lr = LogisticRegression().fit(Xtr, ytr)
for name, m in (("boosting, raw", raw), ("boosting + isotonic", iso), ("logistic", lr)):
    p = m.predict_proba(Xte)[:, 1]
    print(f"{name:<20} auc {roc_auc_score(yte, p):.3f}  brier {brier(yte, p):.3f}  ece {ece(yte, p):.3f}")

p = raw.predict_proba(Xte)[:, 1]
hi = p >= 0.9
print("raw boosting scored >= 0.9:", int(hi.sum()), "rows, actual positive rate", round(float(yte[hi].mean()), 3),
      "mean score", round(float(p[hi].mean()), 3))
```

Running it prints:

```text
boosting, raw        auc 0.808  brier 0.219  ece 0.184
boosting + isotonic  auc 0.817  brier 0.175  ece 0.023
logistic             auc 0.821  brier 0.173  ece 0.009
raw boosting scored >= 0.9: 2154 rows, actual positive rate 0.793 mean score 0.984
```

All three models rank about equally well (AUC 0.808 to 0.821), so an AUC-only comparison would call this a tie. Calibration tells a different story. The raw boosted model, trained for 400 rounds with no early stopping, has a Brier score of 0.219 and an ECE of 0.184: on average its stated probabilities are off by 18 points. Look at the top bin. Of the 6,000 test rows, 2,154 scored 0.9 or higher with a mean score of 0.984, yet only 79.3% of them were really positive. Isotonic calibration cuts the ECE to 0.023 and the Brier score to 0.175, and also nudges AUC up to 0.817 because the raw model had overfit. The plain logistic regression, with no repair at all, is already best (ECE 0.009), a reminder that a simpler model can be better calibrated than a stronger-looking one.

## Real-life scenario

A lender prices loans from the model's repayment probability: a loan scored 0.98 gets the cheapest rate. The boosted model above would make that promise to more than a third of applicants (2,154 of 6,000 scored at least 0.9), but only about 79% of them repay. What if the lender ships it? It underprices the risk in exactly the group it trusts most, and the losses show up months later as a surprise. The fix costs one afternoon: calibrate on held-out data, publish the reliability table with the model, and re-check it each month, because calibration drifts when the customer mix changes.

## Common mistakes

- Judging a probability model by AUC alone.
- Calibrating and testing on the same rows.
- Trusting ECE from tiny bins, or from one bin choice only.
- Assuming a more accurate model is better calibrated.
- Calibrating once and never re-checking after the data changes.

## Check yourself

1. Two models have the same AUC. One is calibrated, one is not. Which decisions can tell them apart?
2. What does it mean that Brier score is a "proper" scoring rule?
3. In the table above, why is the top bin the most dangerous place for an overconfident model?
4. What if you fit the isotonic mapping on the same rows the booster trained on? What would the reliability table look like, and why would it mislead you?
