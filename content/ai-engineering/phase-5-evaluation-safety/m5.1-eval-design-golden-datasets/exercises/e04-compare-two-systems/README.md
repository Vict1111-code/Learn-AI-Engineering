# E04. Compare two systems: is the difference real?

**Scenario.** The team ran the current prompt (A) and a new one (B) on the same 200 eval cases. B passes 10 more. Before anyone switches, you write the comparison the team will use from now on: pass rates with intervals, the paired counts of fixed and broken cases, an exact McNemar test and a paired bootstrap interval for the difference, and a decision rule written down in advance.

Only the Python standard library is needed.

**Task.** `a` and `b` are lists of 0 and 1 (fail and pass), one per case, in the same case order.

- `wilson(k, n, z=1.96)`: the Wilson interval for `k` passes out of `n` as a tuple rounded to 4 places. Raise `ValueError` if `n` is 0.
- `paired_counts(a, b)`: `{"both": ..., "neither": ..., "fixed": ..., "broke": ...}` where `fixed` is A fail and B pass. Raise `ValueError` if the lengths differ.
- `mcnemar_exact(fixed, broke)`: the two-sided exact p-value: `min(1, 2 * sum(C(n, i) for i in 0..min(fixed, broke)) / 2**n)` with `n = fixed + broke`; `1.0` when `n` is 0. Round to 4 places.
- `bootstrap_diff(a, b, rounds=2000, seed=0)`: with `rng = random.Random(seed)`, repeat `rounds` times: draw `len(a)` case indexes with `rng.randrange(len(a))`, and compute the mean of `b[i] - a[i]` over those indexes. Sort the results; return `(low, high, share_positive)` where `low` is the value at position `int(0.025 * rounds)`, `high` at `int(0.975 * rounds) - 1`, and `share_positive` is the share of results above 0, all rounded to 4 places.
- `decide(a, b, min_gain=0.03, alpha=0.05, seed=0)`: return `"switch"` if B's pass rate minus A's is at least `min_gain`, the McNemar p-value is below `alpha` **and** the bootstrap `low` is above 0; `"keep"` if the gain is 0 or less; otherwise `"need more data"`.

**What if** the team compared two unpaired pass rates instead? The noise from cases that are simply hard for every system would hide a real but small improvement, or make a lucky one look real.
