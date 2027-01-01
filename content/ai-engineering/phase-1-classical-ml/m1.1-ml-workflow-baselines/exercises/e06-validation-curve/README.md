# E06. Too simple, too complex: the validation curve
**Scenario.** A solar installer in Kaduna wants to predict how much power a panel gives over the day from the hour alone. A junior analyst tries a straight line, then polynomials of higher and higher degree, and keeps the one with the smallest *training* error. Your job is to draw the two curves that settle the argument: error on training data and error on validation data, for every degree, and, for one degree, how the errors change as you add training rows.

**Task.** Implement, with NumPy. Fit every polynomial with `np.polynomial.Polynomial.fit(x, y, degree)` (it rescales `x` for you, so high degrees stay stable). "MSE" is the mean of squared errors.

- `validation_curve(x_tr, y_tr, x_va, y_va, degrees)`: a list with one tuple `(degree, train_mse, val_mse)` per degree, in the given order. Plain floats.
- `learning_curve(x_tr, y_tr, x_va, y_va, degree, sizes)`: for each `size`, fit on the **first** `size` training rows only and return `(size, train_mse, val_mse)`, where `train_mse` is measured on those same rows.
- `pick_degree(curve, tol=0.0)`: from the output of `validation_curve`, the **smallest** degree whose `val_mse` is at most the lowest `val_mse` plus `tol`.
- `diagnose(train_mse, val_mse, target_mse, gap_tol)`: return `"underfit"` when `train_mse > target_mse` (even training data is not learned well), else `"overfit"` when `val_mse - train_mse > gap_tol`, else `"good"`.

**Why this is a piece of the project.** The project asks you to say in plain words whether your churn model beats the baselines by more than the noise. These two curves, and the "simplest model within tolerance" rule, are how you argue that the model is not too simple and not memorising.

**What if** the learning curve's validation error is still falling at the largest size? Then more data would probably help, and that is worth telling the manager before anyone spends a month on a cleverer model.

*Adapted from the 01 Edu subject [model-selection-methodology, exercise 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/model-selection-methodology), rewritten for this course.*
