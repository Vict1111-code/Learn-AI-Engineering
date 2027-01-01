# E06. Preprocessing that travels with the model

**Scenario.** Kora's new late-delivery model takes three inputs: the order value in naira, the distance in kilometres and the delivery zone. In training, missing distances were filled with the **training** average, numbers were scaled with the **training** mean and spread, and each zone became a column of 0s and 1s. Then the server was written by another team. It filled missing values with 0, scaled with each day's own average and crashed on a zone that opened after training. Offline the model scored 0.86; live it behaved like a coin. This is **training-serving skew**, and the fix is to learn the preprocessing once, on the training data, save it **with** the model, and apply exactly the same numbers when serving.

Only the Python standard library is needed (`json`, `math`).

**Task.** In `solution.py`. A row is a dict; a missing value is `None` or an absent key.

- `fit(rows, numeric, categorical)`: learn from the training rows and return a JSON-friendly dict:
  `{"numeric": {col: {"mean": m, "std": s}}, "categorical": {col: [sorted categories]}}`.
  `m` is the mean of the values that are present; `s` is their population standard deviation, or `1.0` if it is 0 (so nothing is divided by zero). Categories are the distinct present values, as strings, sorted.
- `transform(row, stats)`: one list of floats: first each numeric column, in sorted order of the column names, as `(value - mean) / std`, where a missing value is replaced by the mean (so it becomes 0.0), rounded to 6 places; then, for each categorical column in sorted order of the names, one 0.0/1.0 per known category. A category that training never saw, or a missing one, gives all zeros for that column.
- `save(stats)` and `load(text)`: turn the stats into a JSON string (`sort_keys=True`) and back, so the numbers can be stored next to the model file and read by the server. (JSON with sorted keys changes the order of the columns, which is why `transform` sorts them.)
- `skew(stats, rows)`: for each numeric column, how far the **serving** rows' mean has moved from the training mean, in training standard deviations: `abs(serving_mean - mean) / std`, rounded to 3 places (ignore missing values; `None` if none are present). Also report, under the key `"unseen"`, a dict with the share of rows (rounded to 3) whose category is missing or not in the training list, per categorical column (0.0 if there are no rows).

**Why this is a piece of the project.** The project's ticket router builds its vocabulary from the training tickets and counts words it has never seen. This is the same idea for numbers and categories: fitted once, saved with the model version in the registry, and watched in production.

**What if** the server scales each day's data with that day's own mean? A day when every order is large looks, after scaling, exactly like an ordinary day. The model can no longer see the thing it was trained to react to.

**What if** a new delivery zone opens? The all-zeros column keeps the server running, and the `unseen` share in `skew` tells you how many customers the model is guessing for. When it grows, that is a reason to retrain (exercise 4).

*Adapted from the 01 Edu subject [Machine Learning Pipeline, exercises 1 and 2 (imputer and scaler)](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/machine-learning-pipeline), rewritten for this course.*
