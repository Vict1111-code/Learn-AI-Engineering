# E02. A large batch on a small GPU
**Scenario.** The paper used batches of 256. Your GPU holds 40. With batches of 40 the training is noisier, and the settings of the paper no longer fit. But a gradient is a sum, and a sum can be computed in pieces.

**Task.**

- `split_sizes(batch, limit)`: a list of sizes that add up to `batch`, none larger than `limit`, as few as possible, and as equal as possible: they differ by at most 1, the larger ones first. `split_sizes(256, 40)` gives seven pieces, four of 37 and three of 36.
- `accumulated_step(model, optimizer, loss_fn, X, y, limit, clip=None)`: one optimizer step for the whole batch, but never more than `limit` rows at once. `loss_fn(model(x), y)` returns the **mean** of its rows. The result must be the same as with the whole batch at once, also if the pieces have different sizes. If `clip` is given, clip the norm of the *finished* gradient. Return the mean loss of the whole batch as a float.
- `safe_to_accumulate(model)`: `False` if the model contains a batch norm layer (1-, 2- or 3-dimensional) that is in training mode, because it computes its statistics from each small piece. Otherwise `True`.

**What if** you simply called `backward()` for each piece and forgot to scale the loss? With seven pieces the gradient would be about seven times too large. With SGD the training would explode. With Adam you would hardly notice, and clipping would act at every step.
