# E08. Pin the generation settings

**Scenario.** Example 3 of this module found it: calling `generate` with no settings is greedy for one model and sampling for another, because each model ships its own `generation_config.json`. Chiamaka is about to compare two models for a legal-aid chatbot in Port Harcourt, and wants to be sure that the only difference between the two runs is the model. You write the tool that works out which settings a run really used, finds the settings that had no effect, and says whether two runs are comparable.

Only the Python standard library is needed. A setting is a key of a dictionary. `DEFAULTS` in the starter holds the library's defaults for the keys that matter here.

**Task.**

- `effective(generation_config, call)`: start from `DEFAULTS`, then apply the model's `generation_config`, then the arguments of the `call`, each overwriting the one before. Keys that are not in `DEFAULTS` are kept too. Returns a new dictionary; do not change the inputs.
- `ignored(settings)`: without sampling, `temperature`, `top_k` and `top_p` do nothing (the library only warns). If `settings["do_sample"]` is false, return the sorted list of those three keys whose value differs from `DEFAULTS`. Otherwise return `[]`.
- `differences(run_a, run_b, allowed=("model",))`: each run is a dictionary of effective settings. The sorted list of keys whose values differ, or that only one run has, leaving out the keys in `allowed`.
- `comparable(run_a, run_b)`: `True` only if `differences` is empty, and, when the runs sample (`do_sample` true), both have a `seed` that is not `None`.

**Why this is a piece of the project.** The project's comparison is only fair if both models ran with the same, written-down settings. Print `effective(...)` for both runs in your report.

**What if** you set `temperature=0.2` but the model's config says `do_sample: false`? Your temperature is silently ignored, and you believe you tested a "low temperature" that never happened. `ignored` catches that before you write it into a report.
