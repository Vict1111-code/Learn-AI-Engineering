# E07. Map the valley before you walk down it

**Scenario.** Before she trusts gradient descent, Zainab, who prices deliveries for a courier in Abuja, wants to **see** the loss. For a line `cost = a * km + b`, every pair `(a, b)` has a mean squared error. If you compute it for a whole grid of pairs, you get a map of the valley, and the lowest point of the map should be close to where gradient descent ends. With NumPy broadcasting, the whole grid is one expression, with no loop over `a` or `b`.

**Task.** In `solution.py` write three functions, NumPy only.

1. `mse(a, b, x, y) -> float`: the mean of `(a * x + b - y) ** 2` for one pair.
2. `mse_grid(x, y, a_values, b_values) -> np.ndarray` returns an array of shape `(len(a_values), len(b_values))` whose entry `[i, j]` is `mse(a_values[i], b_values[j], x, y)`. Build it with broadcasting: give `a` the shape `(A, 1, 1)`, `b` the shape `(1, B, 1)` and `x` the shape `(1, 1, n)`, and take the mean over the last axis. Do not loop over the grid.
3. `best_on_grid(x, y, a_values, b_values) -> tuple[float, float, float]` returns the `(a, b, loss)` of the lowest point of the grid, as Python floats. `np.argmin` gives a flat position; `np.unravel_index` turns it into `(i, j)`.

`x` and `y` must be 1-D and of the same length, otherwise `ValueError`.

**Why this is a piece of the project.** The project fits the same line twice, by gradient descent and by the closed formula, and the two must agree. A grid gives you a third, independent answer that needs no calculus at all, so a mistake in either method shows up.

**What if** the grid is too coarse, with steps of 50 naira per km? The lowest point of the grid can then be far from the true lowest point. A grid tells you roughly where the valley is; gradient descent, or the formula, finds the exact bottom.

**What if** the grid is huge: 800 values of `a`, 800 of `b`, and 10,000 deliveries? The broadcast array has 6.4 billion numbers and will not fit in memory. Then you loop over one axis (say `a`, in chunks) and broadcast the other. Shapes decide the cost of your code.

*Adapted from the 01 Edu subject [Linear regression with scikit-learn, exercise 5](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/linear-regression-with-scikit-learn) (the grid of MSE values), rewritten for this course.*
