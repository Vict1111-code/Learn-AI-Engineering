# E06. Scale with the past, test on the future

**Scenario.** A solar-panel company in Kaduna predicts each day's battery output from six sensor readings. The network trained badly: "flat from the start", sick run 1 of your playbook. A colleague found that one column is the light level in lux, with values around 80,000, while the others are around 1. After scaling, the training loss finally fell, and the test score looked excellent. Too excellent: the scaler had been fitted on *all* days, the future test days included. You write the pipeline the careful way.

**Task.** `X` is a NumPy array of shape `(days, features)` in time order, and `y` holds one target per day.

- `split_in_order(X, y, test_share)`: no shuffling. The **last** `n_test = max(1, int(len(X) * test_share))` rows are the test part, the rows before them the training part. Return `(X_train, X_test, y_train, y_test)`. Raise `ValueError` if `n_test` would leave no training row, or if `test_share` is not strictly between 0 and 1.
- `fit_standard(X_train)`: return `(mean, std)`, one value per column, with `std` computed as NumPy's default (`ddof=0`). A column with `std == 0` gets `std = 1.0`, so that it becomes 0 and not `nan`.
- `transform(X, stats)`: `(X - mean) / std` with the stats from `fit_standard`. Works for any number of rows, so the same stats serve the training part, the test part and tomorrow's single day.
- `badly_scaled(X, ratio=100.0)`: the sorted list of column numbers whose `std` is more than `ratio` times larger, or more than `ratio` times smaller, than the **median** of all column `std`s. This is the check that would have found the lux column in one second.

**What if** you fitted the scaler on all rows? The mean and spread of the test days leak into the training. For sensor data with a trend, such as a panel that slowly gets dusty, this can make the test score much better than any real future day will be. Fit on the past, apply to the future, always.

**What if** you forgot to scale the test part and evaluated the model on raw values? Every prediction would be nonsense, and the "model is bad" conclusion would be wrong. This exact slip (training on scaled data, evaluating on unscaled data) is one of the most common evaluation bugs: sick run 7 of your playbook.

**Why this is a piece of the project.** Sick runs 1 and 7 of the playbook need a healthy version, and `badly_scaled` is a check that belongs in your doctor: it runs before the first step, costs nothing, and names the guilty column.

*Adapted from the 01 Edu subject [Keras 2, exercise 2](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/keras-2), rewritten for this course.*
