# E05. Scale the inputs before you walk downhill
**Scenario.** A logistics company in Port Harcourt predicts delivery cost from two columns: the distance in metres (values up to 40,000) and the number of parcels (values up to 12). The first training run "did nothing" for 10,000 steps, and then diverged when someone raised the learning rate. Nothing is wrong with the optimizer. The two columns live on scales that differ by a factor of thousands, so the loss surface is a ravine far worse than the one in lesson 1. Standardising the columns turns it back into a round bowl.

**Task.** Write, with NumPy:

- `fit_scaler(X)`: return `(mean, std)` of each column of the training matrix, with `std` dividing by the number of rows. A column whose `std` is 0 gets `std = 1`, so that it is left as zeros instead of becoming `nan`.
- `apply_scaler(X, mean, std)`: return `(X - mean) / std`. Do not change `X`.
- `curvature_ratio(X)`: the largest eigenvalue of `X.T @ X / n` divided by the smallest, as a `float` (use `np.linalg.eigvalsh`). A ratio near 1 is a round bowl; a large ratio is a ravine.
- `steps_to_fit(X, y, lr, tol=1e-6, max_steps=10000)`: full-batch gradient descent on `mean((X @ w + b - y)**2)`, starting from `w = 0`, `b = 0`. The gradients are `2 * X.T @ r / n` and `2 * mean(r)` with `r = X @ w + b - y`. Stop as soon as the largest absolute value of all gradients is below `tol`, and return the number of steps taken. Return `None` if it is not reached within `max_steps`, or if a loss becomes infinite or `nan`. No warnings.

**Why this is a piece of the project.** A fair comparison of optimizers is worthless on inputs that are not scaled: the winner is whichever method happens to survive the ravine. Scale first, with numbers from the training rows only, and reuse them for validation and test.

**What if** you computed the mean and std on all the rows, test rows included? The test rows would have shaped the model's inputs, and the test score would be a little too good. Fit the scaler on the training rows, then *apply* the same two arrays to every other split.

*Adapted from the 01 Edu subject [keras, exercise 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/keras), rewritten for this course.*
