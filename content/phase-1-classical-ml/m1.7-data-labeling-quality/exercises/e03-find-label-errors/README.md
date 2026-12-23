# E03. Let the model point at your wrong labels
**Scenario.** You have 20,000 labelled support tickets and suspect that several percent of the labels are wrong. Re-reading them all would take weeks. A model trained on the *other* rows can tell you where to look first: rows where it is confidently sure of a different answer.

**Task.** `labels` holds class numbers `0..k-1`. `probs` is an `(n, k)` array of **out-of-fold** probabilities (each row predicted by a model that did not train on it). Implement:

- `class_thresholds(labels, probs)`: an array of length `k`. For class `j`, the mean of `probs[:, j]` over the rows **labelled** `j`. This is how confident the model usually is about that class. A class with no rows gets `1.0`.
- `find_label_issues(labels, probs)`: row numbers that look mislabelled, most suspicious first. For each row, take the classes `j` where `probs[i, j] >= threshold[j]`, and among them the one with the highest probability. If that class exists and differs from the row's label, the row is an issue. Order by `probs[i, label]` from lowest to highest; ties by row number. Return an integer array.
- `review_precision(issues, truly_wrong, top)`: of the first `top` issues, the share that are in the set `truly_wrong`. Return `0.0` if there are none.

**What if** you used probabilities from a model trained on the same rows? It has already memorised the wrong labels and agrees with them, so the errors become invisible.
