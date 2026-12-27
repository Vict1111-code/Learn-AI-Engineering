# E01. A tiny experiment tracker

**Scenario.** Three people trained the ticket classifier last month. One model is in production, and nobody can say which settings or data produced it, so nobody can rebuild it. An **experiment tracker** records every training run: its settings (parameters), what it scored (metrics), which data it saw, and which code ran. Tools such as MLflow do this at scale; you build the core of one to see what it must record.

Only the Python standard library is needed.

**Task.** In `solution.py`, write a class `RunTracker`.

- `log(params, metrics, data_fingerprint, code_version)`: store a run and return its id: `"run-001"`, `"run-002"` and so on. Store copies of the dicts, so later changes by the caller do not alter the record.
- `get(run_id)`: the stored run as a dict with keys `run_id`, `params`, `metrics`, `data_fingerprint`, `code_version`; `KeyError` if unknown.
- `best(metric, mode="max", where=None)`: the id of the run with the highest (or, with `mode="min"`, lowest) value of `metric`, among runs that have it and, if `where` is a dict, whose params contain all of its key-value pairs. Ties go to the earlier run. `None` if no run qualifies.
- `compare(a, b)`: `{"params": {name: (value_in_a, value_in_b)}, "metrics": {name: value_in_b - value_in_a}}` for params that differ (including ones present in only one run, with `None` for the missing side) and metrics present in both (difference rounded to 4 places).
- `reproducible(a, b)`: `True` if two runs had the same params, data fingerprint and code version (so they should give the same model).

**What if** you only logged metrics? You would know that some run reached 0.91, and have no way to train it again. The parameters, the data fingerprint and the code version are what make a result repeatable.
