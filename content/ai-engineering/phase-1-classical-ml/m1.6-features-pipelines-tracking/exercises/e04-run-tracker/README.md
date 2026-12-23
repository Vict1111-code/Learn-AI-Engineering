# E04. An experiment tracker in one file
**Scenario.** "The good model from Tuesday" cannot be found. Nobody wrote down which settings or which data produced it. Real trackers such as MLflow solve this with a server and a web page, but the idea fits in one file: every run appends one line that says what went in and what came out.

**Task.** Implement:

- `fingerprint(obj)`: the first 12 hex characters of the SHA-256 of `json.dumps(obj, sort_keys=True)`. The same settings in a different order give the same fingerprint.
- `RunTracker(path)`: stores runs in a JSON Lines file (one JSON object per line).
  - `log(params, metrics, data_version, note="")`: append one line with the keys `run_id`, `params`, `metrics`, `data_version` and `note`, then return the `run_id`. The id is `f"{number:04d}-{fingerprint({'params': params, 'data_version': data_version})}"`, where `number` counts from 1. Never rewrite earlier lines. Raise `ValueError` if any metric is `nan` or infinite.
  - `runs()`: all runs as a list of dicts, oldest first; an empty list if the file does not exist.
  - `best(metric, higher_is_better=True)`: the run with the best value, ignoring runs without that metric; the earliest wins a tie; `None` if there are none.
  - `diff(run_id_a, run_id_b)`: `{name: (value_in_a, value_in_b)}` for every parameter whose value differs; use `None` where a run does not have it. Include `"data_version"` when that differs. Raise `KeyError` for an unknown id.

**What if** two runs have identical settings and different scores? Then something you did not record changed: the data, the seed or the code. That is why the data version is part of the id.
