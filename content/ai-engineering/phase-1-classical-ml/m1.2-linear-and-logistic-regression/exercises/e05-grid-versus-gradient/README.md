# E05. Search the grid, or walk downhill?
**Scenario.** A bakery in Enugu sells more bread on cooler mornings. The owner wants one line, `loaves = a * temperature + b`. Your colleague proposes to try every pair `(a, b)` on a fine grid and keep the best one. It works for two numbers. You want to show why nobody fits a model with 50 weights this way, and what gradient descent does instead.

**Task.** Implement, with NumPy, for 1-D arrays `x` and `y`:

- `mse_line(a, b, x, y)`: the mean of `(a * x + b - y) ** 2`, as a float.
- `grid_search_line(x, y, a_values, b_values)`: try every pair from the two 1-D arrays and return `(a, b, mse)` for the lowest MSE, as floats. Compute all the losses at once with broadcasting (no Python loop over pairs). On ties keep the pair that comes first when `a` runs over `a_values` in order and, for each `a`, `b` runs over `b_values`.
- `gradient_descent_line(x, y, lr=0.1, steps=100, a0=0.0, b0=0.0)`: start at `(a0, b0)` and take `steps` steps of `a -= lr * da`, `b -= lr * db`, with `da = 2 * mean(err * x)`, `db = 2 * mean(err)` and `err = a * x + b - y`. Return an array of shape `(steps + 1, 2)`: the starting point, then `(a, b)` after each step.

**Why this is a piece of the project.** Your project fits its models with the same kind of loop. Knowing how the loss falls step by step, and what a too-big learning rate does, is how you debug the fit when it returns `nan`.

**What if** there were 50 weights? A grid of only 5 values per weight has `5 ** 50` points, about `10 ** 35`. Gradient descent needs one gradient per step, whatever the number of weights. That is the whole reason it is used.

*Adapted from the 01 Edu subject [linear-regression-with-scikit-learn, exercise 5](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/linear-regression-with-scikit-learn), rewritten for this course.*
