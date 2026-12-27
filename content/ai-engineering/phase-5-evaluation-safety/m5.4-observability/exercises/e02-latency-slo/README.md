# E02. Latency percentiles and an SLO

**Scenario.** The team promised that 95 percent of support conversations get an answer within 6 seconds, and that fewer than 2 percent fail. You turn a day of request records into the numbers that tell you whether the promise held, per route, and how much of the month's error budget is left.

Only the Python standard library is needed.

**Task.** In `solution.py`. A request is a dict `{"route": str, "latency_ms": int, "ok": bool}`.

- `percentile(values, q)`: the nearest-rank percentile, `q` between 0 and 100: sort the values and return item number `ceil(q / 100 × n)` (counting from 1), or the smallest value when `q` is 0. Raise `ValueError` on an empty list.
- `route_summary(requests)`: a dict from route to `{"n", "p50", "p95", "p99", "error_rate"}`, with `error_rate` rounded to 3 places. Latency percentiles include failed requests.
- `slo(requests, target_ms, objective)`: the share of requests that were ok **and** faster than or equal to `target_ms` is the `good_ratio` (rounded to 4 places). Return `{"good_ratio", "met", "budget_used"}`, where `met` is `good_ratio >= objective` and `budget_used` is the share of the allowed bad requests that were used: `(1 - good_ratio) / (1 - objective)`, rounded to 3 places.

**What if** you watched the average latency? A few 20-second waits hide inside a comfortable 3-second mean, and they are exactly the users who give up.
