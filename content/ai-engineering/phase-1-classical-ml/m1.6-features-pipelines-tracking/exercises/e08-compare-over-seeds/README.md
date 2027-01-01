# E08. Compare settings over seeds, not over one run

**Scenario.** Two engineers at a logistics start-up in Nairobi argue about tree depth. One ran depth 4 once and got 0.765. The other ran depth 8 once and got 0.780. Example 5 of this module shows what eight seeds each would have told them: the ranges overlap and the averages differ by one point. Your tracker from E04 already stores every run. Now you add the question that should be asked before any argument: *is the difference bigger than what a new seed changes?*

**Task.** A run is a dict like the ones your tracker stores: `{"params": {...}, "metrics": {...}}`, where one of the params is usually a seed. Plain Python.

- `summarise(runs, param, metric)`: group the runs by the value of `params[param]` and return `{value: {"n", "mean", "min", "max"}}` of the metric. Skip runs that lack the param or the metric. Raise `ValueError` if a metric value is `nan` or infinite. Order the result by `str(value)`.
- `overlap(a, b)`: `True` if the ranges `[min, max]` of two summaries overlap; touching counts as overlap.
- `verdict(runs, param, metric, a, b, min_seeds=5, higher_is_better=True)`:
  - `"not enough seeds"` if either setting is missing or has fewer than `min_seeds` runs;
  - `"<a> is better"` if **every** run of `a` beats **every** run of `b` (its worst is better than the other's best), and the same for `b`;
  - otherwise `"no clear difference"`.
  - With `higher_is_better=False` (an error such as RMSE), smaller wins.

**Why this is a piece of the project.** Part C of the Leak-Proof Training Pipeline asks for evidence, and lesson 4 says to compare runs fairly. This is the smallest fair comparison there is, and it reads straight from `runs.jsonl`.

**What if** you compare the best run of each setting? You compare two lucky seeds. With enough seeds, the setting with more variance "wins" more often, whether or not it is better.

**What if** the verdict is "no clear difference"? That is a result, not a failure. Pick the simpler or cheaper setting, write down why, and move on to a question that matters, such as a new feature. "All of one beats all of the other" is a strict rule; module 1.4 taught gentler ones, such as intervals for the difference. Use this rule as the first look.
