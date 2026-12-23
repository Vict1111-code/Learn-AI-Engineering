# E02. A gentle start, a soft landing and a seat belt
**Scenario.** A language model trains well for 4,000 steps. Then one strange batch produces a gradient 300 times larger than usual, the weights jump, and the loss never comes back. Two small functions would have saved the run.

**Task.**

- `lr_at(step, max_lr, warmup, total, min_lr=0.0)`: the learning rate for `step` 0, 1, 2, ...
  - while `step < warmup`: a straight line, `max_lr * (step + 1) / warmup`
  - after that, a cosine from `max_lr` down to `min_lr`: with `x = (step - warmup) / (total - warmup)`, return `min_lr + 0.5 * (max_lr - min_lr) * (1 + cos(pi * x))`
  - from `step >= total`: `min_lr`
  - It must work with `warmup=0`. Raise `ValueError` if `warmup >= total`.
- `clip_by_norm(grads, max_norm)`: `grads` is a dict of arrays. Compute **one** length for all of them together: the square root of the sum of all squared numbers. If it is larger than `max_norm`, multiply every array by `max_norm / norm`. Return `(new_grads, norm)`, with the norm from *before* clipping. Do not change the input. If the norm is `nan` or infinite, raise `ValueError`.

**What if** you clipped each number separately to the range -1 to 1? A gradient of `(100, 1)` would become `(1, 1)`, which points in a different direction. Clipping by the common length keeps the direction and shortens only the step.
