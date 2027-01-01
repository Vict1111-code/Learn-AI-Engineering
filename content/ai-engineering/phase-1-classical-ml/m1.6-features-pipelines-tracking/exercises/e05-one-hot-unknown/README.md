# E05. One column per category, and nothing breaks on Monday

**Scenario.** A loan app trained on customers from Lagos, Abuja and Kano. On Monday it opens in Enugu. Example 3 of this module shows what should happen: the unknown city becomes all zeros, and the app keeps working. A one-hot encoder learns its list of categories from the **training rows only**. After that, the list never changes: not when the test set has a new value, and not when production does.

**Task.** Implement a class `OneHot`, NumPy and stdlib only.

- `OneHot(min_count=1)`. Raise `ValueError` if `min_count < 1`.
- `fit(values)`: turn every value into text with `str()`, except `None`, which becomes the text `"(missing)"`. Keep the categories that appear at least `min_count` times, sorted, in `categories_` (a list). Return `self`.
- `transform(values)`: a float array with one row per value and one column per category in `categories_`. The cell of the row's category is `1.0`, all others `0.0`. A value that is not in `categories_` (never seen, or too rare) gives a row of zeros. Raise `RuntimeError` if `fit` was not called.
- `fit_transform(values)`: both on the same values.
- `feature_names(prefix)`: `["prefix=category", ...]` in column order. Raise `RuntimeError` before `fit`.

**Why this is a piece of the project.** The Leak-Proof Training Pipeline has categorical columns and a test that sends it a value it never saw. This encoder is the step that makes that test pass without special code.

**What if** you fit the encoder on all rows, test set included? The test cities get columns of their own, and the model has weights for them learned from zero training rows. Worse, your evaluation never sees an unknown city, so it never tests what will really happen on Monday.

**What if** a category appears only twice? One-hot gives it a column that the model learns from two rows, which is mostly noise. `min_count` sends rare values to the "unknown" row instead, as scikit-learn's `min_frequency` does.

*Adapted from the 01 Edu subject [Machine Learning Pipeline, exercise 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/machine-learning-pipeline), rewritten for this course.*
