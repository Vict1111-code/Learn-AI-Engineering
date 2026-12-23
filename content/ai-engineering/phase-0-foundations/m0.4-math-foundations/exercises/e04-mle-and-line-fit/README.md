# E04. Fit by gradient descent
**Scenario.** A courier company wants to predict delivery cost from distance. You have `(km, cost)` pairs and believe cost is roughly `w * km + b`.

**Tasks.** In `solution.py`:
1. `bernoulli_mle(flips)` returns the maximum-likelihood estimate of heads probability (fraction of 1s). Raise `ValueError` on an empty list.
2. `gaussian_mle(xs)` returns `(mean, std)` with the MLE standard deviation (divide by n, not n-1).
3. `fit_line(x, y, lr=0.01, steps=5000)` fits `y = w*x + b` by gradient descent on mean squared error and returns `(w, b)`. Start at 0, 0. Scale internally if you need to, but return parameters for the original units.

**What if** the learning rate is too large? The parameters explode instead of settling. You will see it in the tests as `nan` or a huge error.
