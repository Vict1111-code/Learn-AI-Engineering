# E08. Weight decay, by hand

**Scenario.** A cooperative in Kisumu predicts the weekly milk price from twelve numbers, with only 30 weeks of history. The model fits the 30 weeks perfectly and the next week badly. Someone says "add weight decay", someone else says "add L2", and a third person says they are the same thing. You check the claim with arithmetic, then you see the effect on a model whose answer you can compute exactly.

**Task.** NumPy only. Weights are arrays.

- `l2_penalty(weights, lam)`: `weights` is a list of arrays. Return `lam / 2` times the sum of the squares of all their numbers, as a float.
- `sgd_step(w, grad, lr, lam)`: one plain SGD step on `loss + l2_penalty([w], lam)`. The gradient of the penalty is `lam * w`, so the step is `w - lr * (grad + lam * w)`. Return a new array, do not change `w`.
- `shrink_after(lr, lam, steps)`: with a gradient of zero, each step multiplies the weights by `(1 - lr * lam)`. Return the factor after `steps` steps. (This is why it is called weight *decay*: the same thing, seen from the other side.)
- `ridge_fit(X, y, lam)`: linear regression with an L2 penalty, solved exactly. The bias is **not** penalised: centre the columns of `X` and the targets first, solve `(Xc.T @ Xc + lam * I) w = Xc.T @ yc` with `np.linalg.solve`, and set `b = mean(y) - mean(X, axis=0) @ w`. Return `(w, b)`.

**What if** you penalised the bias too? A model of a price around 450 shillings would be pulled towards a price of 0, and the penalty would mostly fight the average instead of the wiggles. This is the same rule as `decay_groups` in E01: one-dimensional parameters are left alone.

**What if** you use Adam instead of SGD? Then "L2 in the loss" and "weight decay" are **not** the same any more, because Adam divides each gradient by its own running size, the penalty's part too. That is why AdamW exists: it shrinks the weights directly, outside the division. With plain SGD, as in this exercise, the two are identical.

**Why this is a piece of the project.** Part E of the playbook asks whether weight decay helps on 200 images. Before you trust a table about it, you should be able to predict its direction on a problem you can solve exactly: a larger `lam` gives smaller weights, a larger training error and, with few examples, often a smaller test error.
