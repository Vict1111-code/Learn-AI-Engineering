# E07. Scale with the training rows, explain in naira
**Scenario.** Your loan model uses monthly income in naira (around 200,000) and prior late payments (0 to 6). Ridge and gradient descent work much better when every column has mean 0 and standard deviation 1, so you standardise. Two mistakes are common: computing the mean and spread on *all* rows (a small leak), and then showing a loan officer weights like "+0.9 per standard deviation", which nobody can use. You will do it right and turn the weights back into "per naira" and "per late payment".

**Task.** Implement, with NumPy, for a 2-D array `X` (rows by columns):

- `fit_scaler(X_train)`: return `(mean, std)`, two 1-D arrays with the mean and the population standard deviation (`np.std`) of each column. Where a column's `std` is 0, use `1.0` instead, so nothing is divided by zero.
- `transform(X, mean, std)`: return `(X - mean) / std`.
- `unscale_weights(w, mean, std)`: `w` was fitted on standardised columns, intercept first. Return the weights for the **original** columns, intercept first, so that `w_orig[0] + X @ w_orig[1:]` equals `w[0] + transform(X, mean, std) @ w[1:]` for every `X`. Each slope is `w[j] / std[j]`, and the intercept is `w[0] - sum(w[1:] * mean / std)`.

**Why this is a piece of the project.** The project asks for `ridge_fit` and `logistic_fit` with "features standardised with training statistics", and a report that explains coefficients in plain language. These three functions sit around every fit you make there.

**What if** a column is constant in the training rows, say every applicant in the sample is from the same state? Its `std` is 0. With `1.0` in its place the scaled column is all zeros, the model gives it no weight, and nothing breaks. Tell the reader the column carried no information in this sample.
