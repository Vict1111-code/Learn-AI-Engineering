# E03. The tools of a training run
**Scenario.** Your training runs, but a colleague with a larger computer gets better results with "the same" settings. The differences are in the small things: the learning rate changes during the run, some weights are left out of the decay, and she collects gradients over several batches. You write these tools and prove that they do what you think.

This exercise needs PyTorch and runs on your own computer. A model here is anything that you call as `model(x, y)` and that returns `(logits, loss)`, like your GPT.

**Task.**

- `learning_rate(step, steps, top, warmup, low=0.1)`: steps count from 0.
  - Warm-up: `top * (step + 1) / warmup` while `step < warmup`.
  - Then half a cosine wave, from `top` at `step = warmup` down to `low * top` at `step = steps`.
  - After that it stays at `low * top`.
- `parameter_groups(model, decay)`: a list of two dictionaries for AdamW. The first holds all parameters with two or more dimensions, with `weight_decay=decay`. The second holds the rest, with 0. A shared parameter appears only once.
- `accumulated_step(model, optimizer, batches, clip=1.0)`: `batches` is a list of `(x, y)` of equal size. **One** update with the average gradient over all batches, as if they had been one large batch. Clip the length of the total gradient at `clip`. Returns `(mean loss, gradient length before clipping)` as numbers. Old gradients must have no influence.
- `evaluate(model, x, y, batch=32)`: the mean loss over all windows, without gradients. The last batch may be smaller, so weigh it correctly. Afterwards the model is in the same mode (training or evaluation) as before.
- `memorize(model, x, y, steps=200, lr=3e-3)`: train on this one batch with AdamW and return the last loss. If a model cannot do this, there is a bug, and more data will not help.

**What if** you forget to divide by the number of batches? The gradient is 8 times too long for 8 batches. Clipping hides this, so the training *almost* works. These are the worst bugs.
