# E02. The loss that became NaN at 3 a.m.
**Scenario.** A training run was fine for six hours. Then the loss printed `nan` and every weight was lost. The model had become very confident about one wrong example, its probability was rounded to exactly 0, and the code took `log(0)`. You will write the losses so that this cannot happen.

**Task.** A **logit** is the raw output of the last layer, before sigmoid or softmax.

- `bce_with_logits(z, y)`: mean binary cross-entropy for logits `z` and labels `y` (0 or 1). Use the stable form `max(z, 0) - z*y + log(1 + exp(-|z|))`.
- `log_softmax(Z)`: for each row, `Z - max` minus the log of the sum of `exp(Z - max)`. Subtracting the largest value first changes nothing mathematically and prevents overflow.
- `cross_entropy(Z, y)`: mean of minus the log-probability of the correct class. `y` holds class numbers, one per row.
- `cross_entropy_grad(Z, y)`: the gradient of that mean with respect to `Z`: `(softmax(Z) - one_hot(y)) / rows`.

No result may be `nan` or infinite for logits as large as 1000, and no warning may appear.

**What if** you clipped the probability to `1e-7` instead? The loss would stay finite, but it would stop growing. For a very wrong prediction the gradient would become exactly zero, so the model would never correct its worst mistake.
