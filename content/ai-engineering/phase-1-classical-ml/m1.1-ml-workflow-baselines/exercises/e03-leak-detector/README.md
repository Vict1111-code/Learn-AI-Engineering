# E03. Catch the leak before the model does
**Scenario.** A churn model scores 97% in testing and 71% in production. Post-mortem: the same customer appeared in both the training and test rows (one row per month), and training included months that came *after* some test months. The model had seen the answers.

**Task.** Implement `find_leaks(train_idx, test_idx, groups=None, timestamps=None)` returning a dict with:

- `"index_overlap"`: sorted list of row indices present in both sets.
- `"group_overlap"`: sorted list of group ids (for example customer ids) that appear in both sets. Empty when `groups` is `None`.
- `"future_in_train"`: `True` when `timestamps` is given and the latest training timestamp is later than the earliest test timestamp.
- `"clean"`: `True` only when all three checks find nothing.

Also implement `time_split(timestamps, cutoff)` returning `(train_idx, test_idx)`: train = rows with timestamp `< cutoff`, test = rows with timestamp `>= cutoff`, both sorted.

**What if** the check says `clean` but you scaled the data using the mean of *all* rows first? That leak is invisible to this function, so you must also keep every fitted step inside the training fold. The next concept explains how.
