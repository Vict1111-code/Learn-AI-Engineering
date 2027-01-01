# E08. The dev and test gap: did we tune to the practice set?

**Scenario.** A small classifier prompt decides whether a support chat must go to a human (`1`, escalate) or stay with the assistant (`0`). The team tuned the prompt for two weeks on the dev set, reading every mistake. Now it runs once on the test set, which nobody has looked at. You compute the usual metrics on both sets, with "escalate" as the positive class, and flag the metrics that drop too much from dev to test: a sign that the prompt learned the dev cases rather than the task.

Only the Python standard library is needed.

**Task.** In `solution.py`. Labels and predictions are lists of `0` and `1`.

- `confusion(y_true, y_pred)`: `{"tp": ..., "fp": ..., "fn": ..., "tn": ...}` with `1` as positive. Raise `ValueError` if the lists differ in length or are empty.
- `binary_metrics(y_true, y_pred)`: `{"accuracy", "precision", "recall", "f1"}`, each rounded to 4 places. Precision, recall or F1 is `0.0` when its denominator is 0. Compute F1 from the unrounded precision and recall.
- `gap_report(dev, test, max_gap=0.05)`: `dev` and `test` are `(y_true, y_pred)` tuples. For each of the four metrics return `{"dev": ..., "test": ..., "gap": round(dev - test, 4), "suspicious": gap > max_gap}`.

**Why this is a piece of the project.** The project's report must show that its test numbers are honest. A dev-to-test gap is the first thing a reviewer looks for, and a big one sends you back to lesson 4: was the test set seen, or is dev too small?

**What if** only 2 percent of chats need a human? A prompt that never escalates has 98 percent accuracy and catches nobody. That is why this report shows recall beside accuracy, and why the escalation slice needs enough cases (E05).

**What if** test is *better* than dev? The gap is negative and nothing is flagged, but look anyway: the two sets may not come from the same traffic.

*Adapted from the 01 Edu subject [Train and evaluate machine learning models, exercises 2 and 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/train-and-evalute-machine-learning-models), rewritten for this course.*
