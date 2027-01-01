# E06. A guard at the edge of the training data
**Scenario.** A forest predicts daily orders for a Lagos food-delivery kitchen. It was trained on days with 0 to 400 orders and temperatures from 24 to 34 °C. Then a big corporate contract starts, and the kitchen gets 900 orders a day. The forest keeps predicting about 400, because a tree can only return averages of training targets it has seen (example 10 of this module). You will build two tools: a guard that flags rows outside the training range, and the split that tests how badly a model extrapolates.

**Task.** Implement, with NumPy, for 2-D arrays (rows by columns):

- `fit_range(X_train)`: return `(lo, hi)`, the minimum and maximum of each column, as float arrays.
- `outside_range(X, lo, hi)`: a boolean array with one value per row, `True` when **any** column is below `lo` or above `hi` for that row. Values equal to `lo` or `hi` are inside.
- `count_outside(X, lo, hi)`: an integer array with one value per column: how many rows are outside the range on that column.
- `extrapolation_split(x, frac=0.7)`: for one column `x`, sort the rows by `x` with a **stable** sort (`np.argsort(x, kind="stable")`). The first `round(len(x) * frac)` rows of that order form the training set, the rest the test set. Return `(train_idx, test_idx)` as sorted integer arrays.

**Why this is a piece of the project.** Part C of the project asks you to train on the lower 70% of `tenure_months`, test on the top 30%, and explain the gap. `extrapolation_split` is that split, and `outside_range` is the guard you would put in front of the model in production.

**What if** the guard flags 30% of today's rows? That is not a bug in the guard. The world has left the data you trained on. Tell the owners, fall back to a simpler rule or a trend model for those rows, and collect new labels.
