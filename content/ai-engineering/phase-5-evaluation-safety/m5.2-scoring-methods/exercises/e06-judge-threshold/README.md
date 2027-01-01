# E06. A judge's threshold, chosen on dev and reported on test

**Scenario.** Your refund-policy judge does not answer pass or fail: it gives each answer a score from 1 to 10. Somebody must choose the score from which an answer counts as a pass. You have expert labels on a dev set and a test set. You compute the true positive and true negative rates at any threshold, the AUC (how well the scores separate good answers from bad ones at all), choose the threshold on dev only, and report what it gives on test.

Pass is the positive class: labels are `1` (the expert passed the answer) and `0`. Only the Python standard library is needed.

**Task.** In `solution.py`.

- `rates_at(scores, labels, threshold)`: the judge passes an answer when `score >= threshold`. Return `(tpr, tnr)` rounded to 4 places. Raise `ValueError` if the lists differ in length, are empty, or have no label `1` or no label `0`.
- `auc(scores, labels)`: over every pair of one expert-passed and one expert-failed answer, count 1 when the passed one scored higher, 0.5 when they scored the same and 0 otherwise; return the mean, rounded to 4 places. Same errors.
- `best_threshold(scores, labels, candidates=range(1, 11))`: the candidate with the highest balanced accuracy `(tpr + tnr) / 2`, the first candidate in order when several tie. Compare the values exactly (from the counts, or with `fractions.Fraction`), not from the rounded rates, or rounding decides the tie.
- `evaluate(dev, test, candidates=range(1, 11))`: `dev` and `test` are `(scores, labels)`. Choose the threshold on dev and return `{"threshold": t, "dev": {"tpr", "tnr"}, "test": {"tpr", "tnr"}, "test_auc": ...}`.

**Why this is a piece of the project.** The project validates a judge on train, dev and test. If the judge gives scores, choosing the cut is part of building it, and it must happen on dev, with test measured once at the end.

**What if** you chose the threshold on test? You would report the best of ten tries on the data you report on. The number looks better and means less, the same mistake as tuning a prompt on the test set.

**What if** the test AUC is much lower than on dev? No threshold will save the judge: its scores do not separate good from bad answers on new data. Go back to its prompt, not to the cut.

*Adapted from the 01 Edu subject [Train and evaluate machine learning models, exercises 4 and 6](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/train-and-evalute-machine-learning-models), rewritten for this course.*
