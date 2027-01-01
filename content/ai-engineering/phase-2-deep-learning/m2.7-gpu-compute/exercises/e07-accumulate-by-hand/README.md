# E07. A big batch in small pieces, by hand

**Scenario.** A crop-yield model for a research station in Ibadan was tuned with a batch of 100 on a large GPU. Now it must be retrained on a laptop GPU that holds 32 rows at a time. Lesson 2 promises that gradient accumulation gives *exactly* the same gradient. You prove it on a model whose gradient you can write by hand, and you find the one detail that breaks the promise: pieces of different sizes.

**Task.** NumPy only. The model is linear, `pred = X @ w + b`, and the loss is the **mean** squared error over the rows it sees.

- `mse_grad(w, b, X, y)`: return `(grad_w, grad_b)` of `mean((X @ w + b - y) ** 2)`: with `r = X @ w + b - y` and `n` rows, `grad_w = 2 * X.T @ r / n` and `grad_b = 2 * r.mean()`.
- `piece_weights(sizes)`: the weight of each piece in the total, `size / sum(sizes)`, as a list of floats.
- `accumulated_grad(w, b, X, y, sizes)`: cut the rows **in order** into pieces of the given sizes, compute `mse_grad` of each piece, and add them up, each multiplied by its weight from `piece_weights`. Return `(grad_w, grad_b)`. Raise `ValueError` if the sizes do not add up to `len(X)` or any size is below 1.

**Check yourself.** With sizes `[32, 32, 32, 4]`, the last piece has weight 0.04. If you simply averaged the four piece gradients, it would get 0.25: the four rows of the last piece would count as much as 32 rows each.

**What if** all pieces have the same size? Then every weight is `1 / pieces`, and "divide each loss by the number of pieces" is right. That is what most tutorials write, and it is why the bug appears only when the batch does not divide evenly, often only in the last step of each epoch.

**What if** the model has batch norm? Its mean and variance are computed per piece, not per batch, so the forward pass itself changes. No weighting can repair that. This is the exception of lesson 2, and `safe_to_accumulate` in E02.

**Why this is a piece of the project.** Your calculator suggests accumulation when the activations are too large. The weights here are what its advice must say in one sentence: "accumulate in `k` pieces and weight each loss by its share of the rows".
