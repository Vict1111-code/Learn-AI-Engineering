# E05. Three traps of half precision

**Scenario.** A translation start-up in Nairobi switched its training to `float16` to fit a larger batch on its one GPU. The loss went down for an hour, then stayed flat; in another run it became `nan`. You do not need a GPU to understand why: NumPy has the same `float16` type. You write the checks that name each trap, and the one number that avoids the first two.

**Task.** NumPy only. Arrays of gradients arrive as `float32`.

- `lost_to_underflow(grads, scale=1.0)`: multiply by `scale` in `float32`, convert to `np.float16`, and return the share of the **non-zero** gradients that became exactly 0. Return `0.0` if no gradient is non-zero.
- `overflows(grads, scale)`: `True` if any value becomes infinite after multiplying by `scale` in `float32` and converting to `float16`. (`float16` cannot hold anything above 65,504.)
- `largest_safe_scale(grads, max_power=24)`: the largest `2 ** k`, for `k = 0, 1, …, max_power`, for which `overflows` is `False`, as a float. Return `None` if even a scale of 1 overflows.
- `update_survives(w, update)`: for arrays of weights and updates, the share of entries where `float16(w) + float16(update)` is **different** from `float16(w)`, computed entirely in `float16`. This is what happens if you keep the weights themselves in 16 bits.

**What if** your gradients are around `1e-8`? `float16` cannot hold numbers much below `6e-8`, so most of them become 0 and those weights stop learning, without any error. Multiply the loss (and so every gradient) by 1024, and they become around `1e-5`, which `float16` holds easily. Divide by 1024 again in `float32` before the update. That is loss scaling, and `largest_safe_scale` is the rule a dynamic scaler follows: as large as possible, halve on overflow.

**What if** the weights themselves are in `float16`? A weight of 1.0 cannot change by less than about 0.0005 in 16 bits. An update of 0.0001 disappears, at every step, forever. This is the flat loss after an hour, and why the master copy of the weights stays in `float32`.

**Why this is a piece of the project.** Your calculator's advice includes "use mixed precision". These checks are the fine print of that advice: which gradients it would lose, and which scale keeps them.
