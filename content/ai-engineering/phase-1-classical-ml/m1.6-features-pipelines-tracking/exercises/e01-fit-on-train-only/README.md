# E01. Learn from training rows only
**Scenario.** A loan model needs incomes with no gaps and on a common scale. Both steps *learn* numbers from data: the median used to fill gaps, and the mean and spread used to scale. If those numbers are learned from all rows, the test rows have already influenced the model.

**Task.** Implement a class `NumericPrep`:

- `fit(X)`: `X` is a 2D float array that may contain `nan`. Per column, store `medians_` (ignoring `nan`), then fill the gaps and store `means_` and `stds_` of the **filled** column (population standard deviation, NumPy's default). A column with zero spread gets a stored std of `1.0`. A column that is entirely `nan` gets median `0.0`. Return `self`.
- `transform(X)`: fill gaps with `medians_`, then return `(filled - means_) / stds_`. Use only stored numbers, never statistics of the `X` passed in. Do not change the input. Raise `RuntimeError` if `fit` was not called.
- `fit_transform(X)`: both steps on the same rows.

**What if** you called `fit_transform` on the test set too? Each set would be scaled by its own numbers, so an income of 300,000 could become the same value as 150,000 did in training. The model would read it wrongly and no error would appear.
