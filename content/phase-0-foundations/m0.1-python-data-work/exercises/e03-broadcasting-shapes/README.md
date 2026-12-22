# E03. Think in shapes

**Scenario.** Four students sat three exams. You need to (a) remove each student's own average so you can see which exams they did relatively better on, and (b) build a table of price in three currencies for every product.

**Tasks.** In `solution.py` implement:

1. `center_rows(a)`: subtract each row's mean from that row. Input `(n, m)`, output `(n, m)`.
2. `convert_prices(prices, rates)`: `prices` has shape `(n,)`, `rates` has shape `(k,)`. Return shape `(n, k)` where entry `[i, j] = prices[i] * rates[j]`.
3. `pairwise_diff(x)`: for a 1-D array of length `n`, return an `(n, n)` array with entry `[i, j] = x[i] - x[j]`.

No loops. Think about shapes before you run anything.

**What if** `convert_prices` got a flat `(n,)` price array and you multiplied it directly with the `(k,)` rates? It would either error or, when `n == k`, silently produce the wrong thing. That silent case is the one to fear.
