# E07. A rule of thumb as a baseline
**Scenario.** The head of customer care at a mobile-data reseller has a rule: "anybody who calls support more than three times is about to leave". It costs nothing, everybody understands it, and it is the model your churn model really has to beat. You will learn the best number of calls from the training customers, then judge the rule on validation customers it has never seen.

**Task.** Implement, with NumPy, for one numeric column `x` and labels `y` (1 = churned):

- `rule_predict(x, threshold)`: an integer array, `1` where `x > threshold`, else `0`.
- `evaluate_rule(x, y, threshold)`: a dict `{"accuracy": ..., "precision": ..., "recall": ..., "f1": ...}` of plain floats for `rule_predict(x, threshold)`. Precision is `0.0` when nothing is flagged, recall is `0.0` when there are no churners, F1 is `0.0` when precision and recall are both 0.
- `fit_rule(x_train, y_train)`: try every distinct value of `x_train` as the threshold and return the one with the highest F1 on the training data, as a plain float. On ties return the **smallest** threshold. If no threshold flags a single churner (F1 is 0 everywhere), return the largest value of `x_train` (the rule then flags nobody).

**Why this is a piece of the project.** The project needs "one heuristic rule you invent", evaluated on validation data next to the majority baseline and the model. This is that rule, fitted on training rows only.

**What if** you chose the threshold by looking at the validation customers? The rule would look better than it is, for the same reason a model tuned on the test set does. Fit on training rows, judge on rows the rule has not seen.
