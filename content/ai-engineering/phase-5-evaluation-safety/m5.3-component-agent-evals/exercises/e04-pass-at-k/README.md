# E04. pass@k and pass^k: one lucky run is not reliability

**Scenario.** You ran an agent 8 times on each of four tasks. A coding assistant only needs one good attempt out of several (the user picks it), so pass@k fits. A customer-facing agent must get it right every time, so pass^k fits. You compute both from the trial counts, without re-running anything.

Only the Python standard library is needed (`math.comb`).

**Task.** In `solution.py`. For a task run `n` times with `c` successes:

- `pass_at_k(n, c, k)`: the chance that at least one of `k` runs, drawn without replacement from the `n`, succeeds: `1 - C(n - c, k) / C(n, k)`. Raise `ValueError` if `k > n` or `c > n`.
- `pass_hat_k(n, c, k)`: the chance that all `k` drawn runs succeed: `C(c, k) / C(n, k)`. Same errors.
- `summarize(results, k)`: `results` maps a task id to a list of booleans, one per run. Return a dict with `"success_rate"` (all runs pooled), `"pass_at_k"` and `"pass_hat_k"` (each the mean over tasks), all rounded to 3 places.
- `flaky(results)`: the sorted list of task ids that both passed and failed at least once.

**What if** you report the average success rate alone? An agent at 75 percent per run sounds decent, but if a customer brings it the same kind of request 8 times, the chance it handles all 8 can be close to zero.
