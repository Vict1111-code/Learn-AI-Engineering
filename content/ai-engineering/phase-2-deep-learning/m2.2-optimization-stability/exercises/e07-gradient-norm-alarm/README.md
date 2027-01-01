# E07. An alarm for the gradient norm
**Scenario.** Example 5 of this module showed one unscaled batch throwing accuracy from 0.974 to 0.185, with a gradient norm of 45 instead of the usual 0.31. A training run for a Lagos bank's document classifier takes two days, and nobody watches the curve at 3 a.m. You write the small monitor that every training loop calls once per step: it remembers the recent norms and raises a flag when a new one is far above normal.

**Task.** Write a class `NormAlarm(window=50, factor=10.0, warmup=5)`:

- `check(norm)` returns `True` (alarm) or `False`, and updates the memory.
  - A norm that is `nan` or infinite always raises the alarm.
  - While fewer than `warmup` normal norms have been seen, never raise the alarm (except for `nan`/infinite): there is no "normal" yet.
  - Otherwise raise the alarm when `norm > factor * median`, where `median` is the median of the **last `window` normal norms**.
  - Only norms that did **not** raise the alarm go into the memory, so a burst of bad batches cannot teach the alarm that bad is normal.
- `alarms` is a list of the step numbers (0, 1, 2, ... counted over every call to `check`) at which the alarm was raised.
- `median()` returns the current median of the memory, or `None` when it is empty.

Raise `ValueError` in the constructor if `window < 1`, `warmup < 1` or `factor <= 1`.

**Why this is a piece of the project.** Part C of the project asks for a protection against bad batches. The alarm tells you *when* to skip a batch or lower the rate, and its list of steps goes straight into your report.

**What if** you used the mean instead of the median? One norm of 45 among forty norms of 0.3 moves the mean from 0.3 to about 1.4, so the next bad batch, at 10 times the mean, could slip under the alarm. The median of the same numbers stays at 0.3.
