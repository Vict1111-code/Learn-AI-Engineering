# E03. Logistic regression from scratch
**Scenario.** A microfinance lender wants a probability that an applicant will miss repayments. Linear regression would give numbers below 0 or above 1 and is the wrong tool; logistic regression squashes a linear score through a sigmoid.

**Task.** Implement:

- `sigmoid(z)`: numerically stable for `z = +-1000` (no overflow warnings, results in `[0, 1]`).
- `log_loss(y, p, eps=1e-12)`: mean negative log likelihood, with `p` clipped to `[eps, 1 - eps]`.
- `predict_proba(w, X)`: `sigmoid(w[0] + X @ w[1:])`.
- `logistic_fit(X, y, lr=0.5, steps=3000, l2=0.0)`: gradient descent on mean log loss plus `(l2 / 2) * ||w[1:]||^2`, returning `w` with the **intercept first**, starting from zeros. The intercept is not penalised. Gradient of the mean loss: `A.T @ (p - y) / n`, plus `l2 * w` for the non-intercept weights.

**Stability note.** Plain gradient descent only stays stable while `lr * l2` is well below 2. Larger products make the weights oscillate and explode. If your fit returns `nan`, shrink the learning rate before suspecting the maths.

**What if** `p` is exactly 0 or 1 for a wrong prediction? Without clipping, `log(0)` gives infinity and one bad row ruins the loss. Clipping caps the damage.
