# E03. Where does it fail?
**Scenario.** Your classifier for returned clothes has 91% accuracy, and the warehouse manager asks, "So is it good?" The number cannot answer. She needs to know *which* items go to the wrong shelf, how often, and whether the machine at least hesitates when it is wrong.

**Task.** `y` holds the true class numbers, `P` has shape `(n, k)` with one row of probabilities per image. The prediction is the class with the largest probability.

- `confusion(y, P)`: a `(k, k)` integer array. Row = true class, column = predicted class.
- `per_class(C)`: `(recall, precision)`, two arrays of length `k`. Recall is the diagonal divided by the row sum, precision the diagonal divided by the column sum. If a sum is 0, the result is `nan`, without a warning.
- `top_confusions(C, names, n)`: the `n` largest entries off the diagonal as a list of `(true_name, predicted_name, count)`, largest first. For equal counts, the lower row comes first, then the lower column. Leave out zeros.
- `worst_failures(y, P, n)`: the row numbers of the `n` wrong predictions with the **highest confidence**, highest first.
- `accept_rate(y, P, threshold)`: the machine decides only when its highest probability is at least `threshold`. Return `(share_decided, accuracy_on_decided)`. If nothing is decided, the accuracy is `nan`.

**What if** you only looked at random failures? You would mostly see doubtful cases that a person could also get wrong. The failures with high confidence show wrong labels, strange photos and shortcuts. They are the ones to print and pin on the wall.
