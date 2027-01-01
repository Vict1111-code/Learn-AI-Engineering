# E05. Is the test set like the rest?
**Scenario.** A microfinance bank in Kano exports 1,000 past loans to a CSV file for the data team. Nobody notices that the export is sorted by status: all the repaid loans first, all the defaults at the end. An analyst takes "the last 20% of the file" as the test set, trains on the rest, and gets a strange result. Before any model, you want a check that says whether a split is fair to every class.

**Task.** Implement, with NumPy:

- `ordered_split(n, test_frac)`: the split you get with no shuffling. The test set is the last `round(n * test_frac)` rows, the training set is the rest. Return `(train_idx, test_idx)` as sorted integer arrays.
- `class_shares(y, train_idx, test_idx)`: a dict with one entry per label of `y`, in sorted order: `{label: (share_in_train, share_in_test)}`, as plain floats. An empty side has share `0.0` for every label.
- `max_share_gap(y, train_idx, test_idx)`: the largest absolute difference between the two shares over all labels, as a float.
- `is_representative(y, train_idx, test_idx, tol=0.05)`: `True` when `max_share_gap` is at most `tol`.

**Why this is a piece of the project.** The project splits customers by group and "stratified as far as possible". This check is how you prove in a test and in the report that the churn share is about the same on both sides.

**What if** the file had been sorted by date instead? A split with no shuffling is then a *time* split, and that may be exactly what you want, because the model will be used on future months. The check still tells you how much the class shares moved over time, which you should report.

*Adapted from the 01 Edu subject [classification-with-scikit-learn, exercise 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/classification-with-scikit-learn), rewritten for this course.*
