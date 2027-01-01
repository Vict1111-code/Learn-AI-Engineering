# E05. Metrics for numbers, on training and test rows
**Scenario.** A farm cooperative in Benue forecasts the price of a tuber of yam at next week's market, so members know when to sell. The analyst reports "MSE 41,000", and nobody knows if that is good. You will compute the usual regression metrics in units people can feel, and put the training and test numbers side by side, because a model that is much better on training rows than on test rows has memorised.

**Task.** Implement, with NumPy. Every function returns a plain float.

- `mse(y, pred)`: mean of squared errors.
- `rmse(y, pred)`: the square root of `mse`, in the target's own units.
- `mae(y, pred)`: mean of absolute errors.
- `r2(y, pred)`: `1 - SS_res / SS_tot`, with `SS_tot` around the mean of `y`. If `y` is constant, return `1.0` when every prediction is exact, else `0.0`.
- `train_test_report(y_tr, p_tr, y_te, p_te)`: a dict `{"train": {...}, "test": {...}, "r2_gap": ...}`, where each inner dict has the keys `"mse"`, `"rmse"`, `"mae"` and `"r2"`, and `r2_gap` is the training R2 minus the test R2.

**Why this is a piece of the project.** Your report card is for a classifier, but lesson 1 ends with "metrics for numbers", and every team that owns a classifier soon owns a regression model too. The train-against-test layout is the same one the headline table uses.

**What if** one market day has a price five times the usual? MSE and RMSE grow a lot, because the error is squared; MAE grows much less. Report MAE when a few odd days should not decide the verdict, and RMSE when big misses are what hurts.

*Adapted from the 01 Edu subject [train-and-evalute-machine-learning-models, exercises 1 and 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/train-and-evalute-machine-learning-models), rewritten for this course.*
