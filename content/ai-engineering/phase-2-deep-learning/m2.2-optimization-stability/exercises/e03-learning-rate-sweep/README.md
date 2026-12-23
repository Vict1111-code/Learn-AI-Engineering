# E03. The learning rate sweep
**Scenario.** You have budget for one long training run and no idea which learning rate to use. A colleague says "0.001 always works". You would rather spend 5% of the budget on short runs and *see* it.

**Task.** The model is linear regression with the loss `mean((X @ w - y)**2)`, so you know the right answer and can study the sweep itself.

- `loss_curve(X, y, lr, steps)`: start with `w = 0`, run full-batch gradient descent and return a list of `steps + 1` losses: before the first step and after every step. If a loss is not finite, or is larger than 1,000 times the first loss, append it and **stop early**. No warnings.
- `verdict(curve, steps)`: one of four words.
  - `"diverged"`: the curve is shorter than `steps + 1`, or the last loss is larger than the first
  - `"unstable"`: otherwise, the loss went up between neighbouring steps in more than 10% of the steps
  - `"too slow"`: otherwise, the last tenth of the run (at least one step) still lowered the loss by more than 1%. Compare the last loss with the loss `max(1, steps // 10)` steps earlier
  - `"good"`: everything else
- `sweep(X, y, lrs, steps)`: a dict `{lr: (last_loss, verdict)}`.
- `best_lr(results)`: the learning rate with the lowest last loss among those that are not `"diverged"`. Raise `ValueError` if there is none.
- `largest_stable_lr(X)`: for this loss, gradient descent diverges above `1 / L`, where `L` is the largest eigenvalue of `X.T @ X / n`. Return `1 / L`.

**What if** you only looked at the final losses? You could not tell a rate that is too small from one that is too large: both end high. The shape of the curve tells them apart, and the two need opposite repairs.
