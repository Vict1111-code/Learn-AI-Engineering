# E01. Confusion matrix and the metrics built from it
**Scenario.** A fraud model flags transactions. 99% of transactions are fine, so "never flag anything" is 99% accurate and useless. You need the counts behind the accuracy.

**Task.** Implement, for binary labels 0/1 (1 is the positive class):

- `confusion_counts(y_true, y_pred)` returns `(tp, fp, fn, tn)` as plain ints.
- `precision(y_true, y_pred)`: `tp / (tp + fp)`; return `0.0` when nothing was predicted positive.
- `recall(y_true, y_pred)`: `tp / (tp + fn)`; return `0.0` when there are no real positives.
- `f_beta(y_true, y_pred, beta=1.0)`: `(1 + b^2) * p * r / (b^2 * p + r)`; return `0.0` when `p` and `r` are both 0.

**What if** you report only accuracy? A model that predicts "negative" for everyone scores 99% on 1%-positive data and catches no fraud. Precision and recall expose that immediately. Beta above 1 weights recall more; below 1 weights precision more.
