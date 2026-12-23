# E04. Small numbers and honest clocks
**Scenario.** Two complaints on one morning. "With half precision, the first layers stopped learning." And: "I bought the faster GPU, and nothing got faster." Both people trusted a number they had not understood.

**Task A: a loss scaler.** `float16` cannot hold numbers below about `6e-8`. Small gradients become exactly 0. The remedy: multiply the loss by a large factor, so that all gradients are larger, and divide again in `float32`.

Class `LossScaler(scale=65536.0, growth_every=2000)` with the attribute `scale` and the methods
- `scale_loss(loss)`: the loss times the scale.
- `unscale(grads)`: a list of `float16` arrays. Return `(ok, new)`: `new` are `float32` arrays divided by the scale, and `ok` is `True` if all of them are finite. Convert **first**, then divide.
- `update(ok)`: if `ok` is `False`, halve the scale and start counting again. If it was `True` for `growth_every` steps in a row, double the scale and start counting again.

**Task B: clocks.**
- `time_step(step, clock, sync, warmup=3, repeats=5)`: the **median** time of one call of `step()`. First run it `warmup` times without counting. A GPU works in the background, so call `sync()` before every reading of `clock()`. `clock` and `sync` are functions that you receive, for example `time.perf_counter` and `torch.cuda.synchronize`.
- `speedup(share, factor)`: a part that takes `share` of the time becomes `factor` times faster. How much faster is the whole? `1 / ((1 - share) + share / factor)`.
- `run_cost(examples, epochs, examples_per_second, price_per_hour)`: the price of a run.

**What if** the GPU waits for the data 60% of the time? Even an infinitely fast GPU would make the training only 1.7 times faster. Compute this *before* you buy.
