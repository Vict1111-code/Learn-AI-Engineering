# E05. The router's confusion matrix

**Scenario.** Kora Home's assistant first **routes** every message: `delivery`, `refund`, `account`, or `human` (hand it to a person at once). When the router is wrong, everything after it works on the wrong problem. You evaluate the router on its own, with its own labels: a confusion matrix, precision and recall for every route, macro F1, and the mistakes it makes most often.

Only the Python standard library is needed.

**Task.** In `solution.py`. `y_true` and `y_pred` are lists of route names; `labels` is the list of all routes, in the order you want rows and columns.

- `confusion_matrix(y_true, y_pred, labels)`: a list of lists where row `i` is the true label `labels[i]`, column `j` the predicted label `labels[j]`, and each cell counts the messages. Raise `ValueError` if the lists differ in length, are empty, or contain a label not in `labels`.
- `per_class(y_true, y_pred, labels)`: a dict from each label to `{"precision", "recall", "f1", "support"}`. Precision is correct predictions of that label over all predictions of it, recall is correct predictions over true messages of it (`support`). Any of them is `0.0` when its denominator is 0. Round the three rates to 4 places; `support` is an int.
- `macro_f1(y_true, y_pred, labels)`: the plain mean of the per-label F1 over all `labels`, computed from the **unrounded** F1 values and then rounded to 4 places.
- `top_confusions(y_true, y_pred, n=3)`: the `n` most frequent mistakes as `((true, predicted), count)`, most frequent first, ties by `(true, predicted)` in alphabetical order.

**Why this is a piece of the project.** The project's suite attributes each failure to the first component that went wrong. A router with its own scores tells you whether a bad answer started at the front door.

**What if** `human` has only 2 messages in 15? Accuracy barely notices if the router never sends anybody to a person, but macro F1 gives the `human` route the same weight as `delivery`. For a route that exists for angry or at-risk customers, recall is the number to watch.

**What if** refunds are often routed to delivery? Read those messages: maybe "my order came broken, I want my money" is both. Then the fix is the label guide, or a rule that "money back" always means refund, not a bigger model.

*Adapted from the 01 Edu subject [Train and evaluate machine learning models, exercise 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/train-and-evalute-machine-learning-models), rewritten for this course.*
