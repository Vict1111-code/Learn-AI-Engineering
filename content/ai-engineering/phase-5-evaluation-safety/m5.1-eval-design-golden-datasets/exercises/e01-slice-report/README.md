# E01. A slice report that shows where the system fails

**Scenario.** Your support assistant scores 88% on the eval set, and the team is pleased. You suspect the average hides weak spots: Pidgin questions, refund questions, long pasted emails. You write the report that breaks results down by slice, shows each slice's size, and flags the slices that miss their target.

Only the Python standard library is needed.

**Task.** Each result is a dict with `"passed"` (bool) and any number of tag keys, such as `"topic"` or `"language"`.

- `slice_report(results, keys, min_size=5)`: for every key in `keys` and every value of that key that appears, compute `{"n": count, "pass_rate": passed / n}` rounded to 4 places. Return a dict keyed by `(key, value)` tuples, plus the key `("all", "all")` for every result. A result without a key is counted under the value `None` for that key. Slices smaller than `min_size` are still reported, with `"small": True`; others have `"small": False`.
- `flag_slices(report, targets, default=0.85)`: `targets` maps a `(key, value)` tuple or a key name (the target for all its values) to a minimum pass rate; anything else uses `default`. Return the `(key, value)` tuples below their target, **excluding** small slices and `("all", "all")`, sorted by pass rate, lowest first (ties by key and value as strings).
- `worst_cases(results, key, value, limit=3)`: up to `limit` failed results in that slice, in their original order.

**What if** you flagged small slices too? A slice of two Hausa questions with one failure would show 50% and top the list, and the team would chase noise. Report small slices, but do not raise alarms from them.
