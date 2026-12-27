# E06. Scale without leaking

**Scenario.** A distance-based model ignores small-unit features when a large-unit feature is present, so you standardize them (lesson 2). The catch: you must learn the scaling from the **training set only**, or the test set has leaked into your model (lesson 1).

**Task.** Using NumPy, write `standardize(X_train, X_test)`.

- Compute the mean and standard deviation of each column **from `X_train` only**.
- Return `(train_scaled, test_scaled)` where each column has had the train mean subtracted and been divided by the train standard deviation.
- Where a column's train standard deviation is `0`, use `1` instead (so you divide by one, not by zero).
- Scale **both** sets with the **train** statistics.

**Hints.** `X_train.mean(axis=0)` and `X_train.std(axis=0)`. Replace zeros in the std with ones using `np.where(std == 0, 1, std)`. Then `(X - mean) / std` for each set, using the same `mean` and `std` for both.

**What if** you scaled the test set with its own mean and std? The test set would have shaped the numbers the model sees, which is a leak, and your test score would no longer predict the real world. Train statistics for both is the rule.

**This is a piece of the project.** You scale features this way before training the classifier.
