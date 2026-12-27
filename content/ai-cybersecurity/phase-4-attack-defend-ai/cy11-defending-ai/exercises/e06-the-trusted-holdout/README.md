# E06. The trusted holdout

**Scenario.** After any retrain you measure accuracy on a trusted holdout the training pipeline never saw (lesson 5). A drop means something changed the model for the worse, poison included.

**Task.** Write `regressed(baseline_acc, new_acc, tol)`.

- Return `True` if `new_acc` is worse than `baseline_acc` by more than `tol` (that is, `new_acc < baseline_acc - tol`), else `False`.

**Hints.** One comparison: `new_acc < baseline_acc - tol`. A small `tol` ignores noise; a real drop clears it.

**What if** you tested `new_acc > baseline_acc`? You would alarm on improvements and miss the regressions you are watching for. The direction matters.

**This is a piece of the project.** This check is the backstop you run after applying your fixes and retraining.
