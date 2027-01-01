# E05. A model registry with stages

**Scenario.** Kora's ticket router has had seven versions in a year. Last Tuesday someone asked "which one is live, and what was live before it?", and it took an hour to find out from chat messages. A **model registry** answers that in one line. Every trained model gets a version number and a link to the run that made it, and it moves through **stages**: `none` when it is first registered, `staging` while it is tested, `production` when it serves users, and `archived` when it is replaced. There is only ever one production version, so the server always knows what to load, and rollback always knows what to go back to.

Only the Python standard library is needed.

**Task.** In `solution.py`, write a class `Registry`.

- `register(name, run_id, metrics)`: add a new version of the model `name` and return its number: 1 for the first version of that name, then 2, 3 and so on. Each name counts on its own. The new version's stage is `"none"`. Keep a copy of `metrics`.
- `stage(name, version)`: the version's stage. Raise `KeyError` for an unknown name or version.
- `info(name, version)`: a dict with `version`, `run_id`, `metrics` and `stage`.
- `promote(name, version, stage)`: move a version to `"staging"`, `"production"` or `"archived"`. Raise `ValueError` for any other stage, and `KeyError` for an unknown version. When a version goes to `"production"`, the version that was in production before (if it is another one) goes to `"archived"`. Record every change of stage as `(version, old_stage, new_stage)` in the order it happened, the archived one first. A promotion to the stage a version already has changes nothing and records nothing.
- `production(name)`: the version in production, or `None`.
- `history(name)`: the list of recorded changes for that name.
- `rollback(name)`: put back the version that was in production **before** the current one: the most recent `(v, "production", "archived")` change for a version other than the current one. Promote it, so the current one is archived, and return its number. Raise `ValueError` if there is nothing to go back to.

**Why this is a piece of the project.** The project's weekly pipeline registers each retrained model and promotes it only if the gate says so. The registry is where the server looks for "the production model", and where you look when the gate was wrong.

**What if** you kept the production model as a file called `model_latest.pkl`? The file name says nothing about which run made it, a retrain overwrites the only copy of the old one, and "roll back" means "train last month's model again and hope it comes out the same".

**What if** two versions could be in production at once? Half the servers would load one and half the other, and nobody could say which model produced a given answer. One production pointer per model keeps the answer simple.
