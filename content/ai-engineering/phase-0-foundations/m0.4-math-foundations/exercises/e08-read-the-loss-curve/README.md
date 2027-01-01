# E08. Read the loss curve, and choose the step

**Scenario.** The courier company's estimator must be retrained every month on the new deliveries, by a script that nobody watches. If the learning rate is wrong, the script must notice by itself: a loss that explodes, or a loss that is still falling when the steps run out, must never be written into the price list. You will write the part that trains, the part that reads the loss curve, and the part that picks a safe learning rate from a short list.

**Task.** In `solution.py` write three functions, NumPy only.

1. `gd_history(x, y, lr, steps) -> list[float]`. Fit `y = w * x + b` by plain gradient descent on the mean squared error, starting at `w = b = 0`, **without** scaling `x`. Each step uses `dw = 2 * mean(err * x)` and `db = 2 * mean(err)` with `err = w * x + b - y`. Return the loss before the first step and after every step: a list of `steps + 1` Python floats. If the numbers overflow, the list simply contains `inf` or `nan`; do not raise, and do not let NumPy print warnings (use `np.errstate`).
2. `diagnose(losses, tol=1e-3) -> str` returns one of three words:
   - `"diverged"` if any loss is not finite, or the last loss is larger than the first;
   - `"converged"` if the loss fell by at most `tol * losses[0]` over the last 10 steps (that is, from `losses[-11]` to `losses[-1]`; use the whole list if it is shorter);
   - `"still falling"` otherwise.
3. `best_rate(x, y, rates, steps) -> float` runs `gd_history` for every rate and returns the rate whose run is `"converged"` with the smallest final loss. If none converged, choose among those that are `"still falling"`. If every rate diverged, raise `ValueError`.

**Why this is a piece of the project.** The project asks for a test that detects a learning rate that is far too high. `diagnose` is that test, and `best_rate` is what the monthly script uses instead of a number somebody typed once and forgot.

**What if** you only looked at the last loss? A run that diverged to `nan` has no "last loss" you can compare: `nan < 5` and `nan > 5` are both false. Check for `nan` and `inf` first, always.

**What if** the best rate is at the edge of your list, for example the largest one that did not diverge? Then the real best may be just outside it. Say so in the report, or try a list that goes further. With standardised inputs, as the project asks, a much wider range of rates is safe.
