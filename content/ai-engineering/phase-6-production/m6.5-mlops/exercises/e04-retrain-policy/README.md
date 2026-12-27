# E04. When to retrain

**Scenario.** Retraining too rarely leaves a stale model in production; retraining every week wastes effort, risks promoting a worse model, and makes it hard to tell what changed. A **retraining policy** turns monitoring signals into a decision, with rules people can read. You write one, and the reason it gives, so the weekly report can say why.

Only the Python standard library is needed.

**Task.** In `solution.py`. `history` is a list of weekly dicts in order, each with `week`, `oov_rate`, `psi`, `accuracy` (accuracy on that week's tickets, or `None` if the labels have not arrived yet) and `labelled` (how many labelled tickets that week has).

`should_retrain(history, week, last_retrain_week, oov_alarm=0.02, psi_alarm=0.1, accuracy_floor=0.75, cooldown=2, min_labelled=200, schedule=0)` returns `(decision, reason)`:

1. `(False, "cooldown")` if `last_retrain_week` is not `None` and `week - last_retrain_week < cooldown`.
2. Let `latest` be the most recent entry with `accuracy` not `None` and `labelled >= min_labelled`. If there is none, `(False, "no labels yet")`.
3. `(True, "accuracy below floor")` if `latest["accuracy"] < accuracy_floor`.
4. `(True, "labelled data drifted")` if `latest["oov_rate"] > oov_alarm` or `latest["psi"] > psi_alarm`.
5. `(True, "scheduled")` if `schedule > 0` and (`last_retrain_week` is `None` or `week - last_retrain_week >= schedule`).
6. Otherwise `(False, "no reason")`.

Also write `first_alarm(history, oov_alarm=0.02, psi_alarm=0.1)`: the first week whose `oov_rate` or `psi` passes its alarm, or `None`. This is when drift became visible, possibly before any labels.

**What if** you retrained as soon as the input drift alarm fired, before any labels from the new period existed? You would train on old data only and get the same stale model again, with a new version number. Drift tells you to look; labels let you fix it.
