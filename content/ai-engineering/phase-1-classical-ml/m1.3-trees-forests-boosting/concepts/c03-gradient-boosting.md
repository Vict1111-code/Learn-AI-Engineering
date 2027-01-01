---
id: c03
title: Gradient boosting
minutes: 60
---

## In plain words

A tailor does not cut a perfect suit in one go. The first fitting shows the sleeves are long, so they are shortened a little; the second fitting shows the waist is loose, so it is taken in a little. Gradient boosting works like these fittings: each new small tree fixes a bit of what the model still gets wrong. The learning rate is how boldly each fix is made. The one thing to remember: many small corrections win, but stop the fittings before you start tailoring to noise.

## Concept

**Gradient boosting** builds a model as a sum of many small trees, each one trained to correct the mistakes of the model so far. Where a forest averages independent deep trees, boosting grows *shallow* trees one after another, and every tree is a small step that reduces the loss. A **learning rate** scales each step. On tabular data, gradient boosted trees are often the most accurate classical model, and tools such as scikit-learn's `HistGradientBoosting`, XGBoost and LightGBM are workhorses in industry.

## Deep dive

**The idea in one loop.** Start with a constant prediction (the mean of the targets for regression). Compute the *residuals*, the gaps between truth and prediction. Fit a small tree to predict those residuals. Add a fraction (the learning rate) of that tree's output to the prediction. Recompute residuals and repeat. For squared error the residual is exactly the negative gradient of the loss, which is where the name comes from; for other losses the tree is fitted to the gradient. Exercise E04 builds this loop with one-split trees (stumps).

**Why shallow trees.** Each tree only needs to be a little better than nothing, because the next one continues the work. Depths of 3 to 6 are common. Deep trees make each step too aggressive.

**Learning rate and number of rounds.** The two trade off. A small learning rate (0.05 to 0.1) with many rounds usually generalises better than a large one with few, but takes longer. The number of rounds is the biggest overfitting control: training loss keeps falling forever, validation loss falls and then rises.

**Early stopping.** Hold out a validation set (or use internal splits), watch validation loss each round, and stop when it has not improved for a set number of rounds. In scikit-learn, `HistGradientBoosting` can do this automatically, and its documentation describes it as fast on large datasets and able to handle missing values natively.

**Other controls.** `min_samples_leaf`, L2 regularisation on leaf values, column and row subsampling (stochastic boosting), and `max_leaf_nodes`. Class imbalance may call for sample weights, which shifts probabilities, so re-choose thresholds afterwards.

**Compared with a forest.** Boosting is usually a little more accurate but more sensitive to its settings, and it can overfit if you let it run. A forest is the safer first try; boosting is the polish. Both need leakage-free validation.

**Interpretation.** Boosted models are not readable like one tree. Use permutation importance, partial dependence plots and error analysis (Module 1.4).

## Technical example

```python
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import log_loss

rng = np.random.default_rng(0)
n = 1500
X = rng.normal(size=(n, 6))
s = ((X[:, 0] > 0.3) & (X[:, 1] < 0.5)) | (X[:, 2] > 1.2)
y = (s ^ (rng.random(n) < 0.15)).astype(int)
Xtr, Xte, ytr, yte = X[:700], X[700:], y[:700], y[700:]

gb = GradientBoostingClassifier(n_estimators=400, learning_rate=0.1, max_depth=3, random_state=0).fit(Xtr, ytr)
test_loss = [log_loss(yte, p[:, 1]) for p in gb.staged_predict_proba(Xte)]
best = int(np.argmin(test_loss)) + 1
print("best rounds", best, "loss", round(min(test_loss), 3))
print("at 400 rounds", round(test_loss[-1], 3))
print("train loss at 400", round(log_loss(ytr, gb.predict_proba(Xtr)[:, 1]), 3))
```

Running it prints:

```text
best rounds 22 loss 0.425
at 400 rounds 0.574
train loss at 400 0.06
```

The model reaches its best validation log loss (0.425) after only 22 rounds. By round 400 the training loss is 0.06, an almost perfect fit, but the validation loss has climbed to 0.574, worse than at round 22 by a third. Nothing about the model changed except the number of rounds: it kept learning the noise.

## Real-life scenario

A data scientist trains a boosted model for 500 rounds "because more is better", sees a spotless training score, and ships it. In production the probabilities turn out to be overconfident: customers scored at 0.97 churn far less often than that. What if she had plotted validation loss against rounds? The minimum at a few dozen rounds would have been obvious, and early stopping would have saved training time, hardware cost and a month of misleading risk scores.

## Common mistakes

- Choosing the number of rounds by training loss.
- Using a large learning rate with many rounds.
- Tuning on the test set instead of an inner validation set or cross-validation.
- Expecting boosted probabilities to be calibrated without checking.
- Using deep trees as weak learners.

## Check yourself

1. What does each new tree in gradient boosting try to predict?
2. Why does a small learning rate usually need more rounds?
3. What if validation loss is lowest at round 22 but you train 400 rounds? State two consequences.
4. Name two controls, other than the number of rounds, that reduce overfitting in boosting.
