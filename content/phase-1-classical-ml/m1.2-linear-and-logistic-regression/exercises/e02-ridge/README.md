# E02. Ridge: a leash on the coefficients
**Scenario.** The same courier data has two nearly identical columns: distance in km and distance in miles from two different systems. Ordinary least squares can give one a huge positive weight and the other a huge negative weight that cancel out. Predictions on the training rows look fine, but a small change in the data swings the weights wildly.

**Task.** Implement `ridge_fit(X, y, alpha)` returning `w` with the **intercept first**, minimising `||y - (w0 + Xw)||^2 + alpha * ||w[1:]||^2`. The intercept is **not** penalised. Use the closed form `solve(A.T @ A + alpha * P, A.T @ y)` where `A` has a leading column of ones and `P` is the identity with `P[0, 0] = 0`.

- `alpha < 0` raises `ValueError`.
- `alpha = 0` must agree with ordinary least squares on well-behaved data.

**What if** you penalise the intercept too? The model would be pulled toward predicting 0 even when the average target is 500, which is wrong for no good reason.
