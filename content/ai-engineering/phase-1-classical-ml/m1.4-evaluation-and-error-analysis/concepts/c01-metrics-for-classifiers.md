---
id: c01
title: Metrics that tell the truth about classifiers
minutes: 60
---

## In plain words

A smoke alarm that never rings is right almost every day, because there is almost never a fire. That does not make it a good alarm. To judge an alarm you ask two questions: when it rings, is there really a fire? And when there is a fire, does it ring? Those are precision and recall, and a classifier needs both answered, not just "how often is it right". The one thing to remember: when the thing you look for is rare, accuracy flatters; count the hits and the misses.

## Concept

A classifier's headline number decides whether anyone trusts it, so the number must answer the question the business is actually asking. **Accuracy** (the share of correct predictions) answers "how often is it right overall?", which is the wrong question whenever one class is rare. This lesson builds the vocabulary you need instead: the **confusion matrix**, **precision**, **recall**, **F-beta**, **ROC AUC** and **average precision**, and how a **threshold** turns a score into a decision.

## Deep dive

**The confusion matrix.** Every prediction lands in one of four cells: true positive (flagged, and really positive), false positive (flagged, but negative), false negative (missed a real positive) and true negative. Everything else in this lesson is arithmetic on those four counts. You write them from scratch in Exercise E01.

**Precision and recall.** *Precision* is `tp / (tp + fp)`: of everything the model flagged, how much was right. *Recall* is `tp / (tp + fn)`: of everything that was really positive, how much did the model find. They pull against each other. Flag more rows and recall rises while precision usually falls. **F-beta** combines them: F1 is their harmonic mean, and a beta above 1 (F2) cares more about recall, a beta below 1 (F0.5) more about precision. Pick beta from the cost of each mistake, not from habit.

**Scores and thresholds.** Most models output a score, and a **threshold** turns it into a yes or no. The default of 0.5 is a convention, not a law. On rare-positive problems it is almost always the wrong threshold, because the score of a real positive is rarely above 0.5 when only 5% of rows are positive. Moving the threshold trades precision for recall without retraining anything.

**ROC AUC.** The ROC curve plots the true positive rate against the false positive rate at every threshold. **AUC** is the area under it, and it has a clean meaning: the probability that a random positive gets a higher score than a random negative, with ties counting as half. It depends only on the *order* of the scores, so it ignores calibration (lesson two) and is blind to which threshold you will use. You compute it from ranks in Exercise E02.

**Average precision.** Plot precision against recall at every threshold and summarise the area: that is average precision (AP). A useless model scores AP close to the positive rate, so AP has a built-in baseline that ROC AUC lacks. When positives are rare and you care about the flagged list being right, AP and the precision-recall curve are more informative than ROC AUC, because ROC's false positive rate divides by the huge negative count and looks good even when the flagged list is mostly wrong.

**Metrics for numbers.** For regression use MAE (mean absolute error, in the target's units, robust to outliers) and RMSE (penalises large errors more). Report which one you chose and why.

## Technical example

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, average_precision_score)

rng = np.random.default_rng(0)
n = 20000
X = rng.normal(size=(n, 4))
logit = -4.2 + 1.6 * X[:, 0] + 1.0 * X[:, 1]
y = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
Xtr, Xte, ytr, yte = X[:12000], X[12000:], y[:12000], y[12000:]
print("positive rate", round(yte.mean(), 3), "positives in test", int(yte.sum()))

model = LogisticRegression().fit(Xtr, ytr)
score = model.predict_proba(Xte)[:, 1]

def report(name, pred):
    print(f"{name:<14} acc {accuracy_score(yte, pred):.3f}  prec {precision_score(yte, pred, zero_division=0):.3f}"
          f"  rec {recall_score(yte, pred):.3f}  f1 {f1_score(yte, pred):.3f}")

report("never flag", np.zeros_like(yte))
for t in (0.5, 0.2, 0.1):
    report(f"threshold {t}", (score >= t).astype(int))
print("roc auc", round(roc_auc_score(yte, score), 3), " average precision", round(average_precision_score(yte, score), 3))
```

Running it prints:

```text
positive rate 0.052 positives in test 416
never flag     acc 0.948  prec 0.000  rec 0.000  f1 0.000
threshold 0.5  acc 0.952  prec 0.647  rec 0.180  f1 0.282
threshold 0.2  acc 0.927  prec 0.358  rec 0.502  f1 0.418
threshold 0.1  acc 0.872  prec 0.241  rec 0.683  f1 0.356
roc auc 0.88  average precision 0.392
```

Only 5.2% of the 8,000 test rows (416) are positive, so the model that never flags anything scores 0.948 accuracy and finds nothing. The real model at the default threshold of 0.5 scores 0.952, a gain of four tenths of a point, yet it is a genuine model: its ROC AUC is 0.88 and its average precision is 0.392, about seven and a half times the 0.052 you would get from random scores. Accuracy hides all of that. Now watch the threshold. At 0.5 the model is precise (0.647) but finds only 18% of positives. At 0.2 recall rises to 0.502 and F1 peaks at 0.418, while accuracy falls to 0.927. At 0.1 recall reaches 0.683 but precision collapses to 0.241 and F1 drops again. **The best threshold by accuracy (0.5) is not the best by F1 (0.2)**, and neither is "right" until you know what a miss and a false alarm cost.

## Real-life scenario

A bank's fraud team asks for a model and receives one with 95% accuracy. The head of risk is delighted until an analyst notes that 95% of transactions are legitimate. What if the team had shipped it on that number alone? A model that flags nothing would score the same, and every fraud would go through. When the team re-reports at a threshold of 0.2, they can say "we catch half of the fraud, and about one in three flagged transactions is really fraud", which lets operations size the review queue (how many alerts per day) and finance price the losses that still get through.

## Common mistakes

- Quoting accuracy on imbalanced data.
- Using the 0.5 threshold without checking it against the costs.
- Reporting ROC AUC alone when positives are rare and the flagged list is what people read.
- Comparing precision across models at different thresholds, which compares different operating points.
- Forgetting the zero-division cases (no predicted positives) and getting `nan` in a report.

## Check yourself

1. A test set is 2% positive. What accuracy does the "never flag" model get, and what are its precision and recall?
2. Why can a model have ROC AUC 0.88 and still find only 18% of positives?
3. What if missing a positive costs ten times as much as a false alarm? Which direction do you move the threshold, and which F-beta suits you?
4. Why does average precision have a built-in baseline while ROC AUC's baseline is always 0.5?
