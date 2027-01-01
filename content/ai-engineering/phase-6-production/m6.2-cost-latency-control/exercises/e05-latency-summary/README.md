# E05. The average hides the slow requests

**Scenario.** Kora's dashboard shows one number for the chat route: "average response time, 2.05 seconds". Support hears a different story: some customers wait ten seconds or more and give up. Both are true. The average is dragged up by a few very slow requests and at the same time hides how slow they are. Engineers describe latency with the **median** (the typical request), the **95th and 99th percentiles** (the slow ones) and the spread, and set their promises (SLOs) on percentiles. You write the summary that goes on the new dashboard.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`. Latencies are lists of milliseconds.

- `percentile(values, p)`: the **nearest-rank** percentile. Sort the values; the answer is the value at position `ceil(p / 100 * n)`, counting from 1. `p` must be above 0 and at most 100, and the list must not be empty, else raise `ValueError`.
- `summary(latencies_ms)`: return `{"mean", "median", "variance", "std", "p95", "p99"}`, each a float rounded to 1 place.
  - The median of an even number of values is the mean of the two middle ones.
  - Variance and standard deviation are for the **whole population** (divide by `n`, not `n - 1`): these are all the requests of the period, not a sample.
  - An empty list raises `ValueError`.
- `meets_slo(latencies_ms, p, limit_ms)`: `True` if the `p`-th percentile is at or below `limit_ms`.
- `share_slower_than(latencies_ms, limit_ms)`: the fraction of requests strictly slower than the limit, rounded to 3 places.

**Why this is a piece of the project.** The project's `cost_check.py` holds your configuration to a latency target as well as a cost target. When a change makes replies longer, the median barely moves while p95 jumps. Report both in `REPORT.md`, and check the percentile, not the mean.

**What if** you set the promise on the average, "2 seconds on average"? One request of 40 seconds and nineteen of 0.1 seconds average 2.1 seconds. The promise would be broken by a system that is fast for almost everyone, and kept by one that is slow for everyone at 2 seconds. Percentiles say what share of people had a bad time.

**What if** you only had 20 requests? The 99th percentile of 20 values is simply the slowest one. Percentiles of the tail need many requests to mean anything: look at them per hour or per day, not per minute.

*Adapted from the 01 Edu subject [math-skills](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/04-Algorithm/math-skills), rewritten for this course.*
