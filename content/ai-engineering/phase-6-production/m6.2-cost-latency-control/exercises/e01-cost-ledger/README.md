# E01. A cost ledger: who is spending what

**Scenario.** The monthly model bill arrived and it is 40% higher than last month. Finance wants to know which customer and which feature caused it, and how much one *successful* answer costs. You write the ledger that turns usage records into those numbers.

Only the Python standard library is needed.

**Task.** In `solution.py`. Prices are in US dollars per million tokens: `prices = {"large": {"input": 3.0, "cached_input": 0.3, "output": 15.0}, ...}`.

- `request_cost(usage, prices)`: `usage` is `{"model", "input_tokens", "cached_input_tokens", "output_tokens", "batch"}`. Cached input tokens are part of `input_tokens` but are charged at the `cached_input` price; the rest at `input`; output at `output`. A batch request costs half. Return dollars rounded to 6 decimal places.
- `ledger(records, prices)`: each record is a usage dict plus `"tenant"`, `"route"` and `"success"` (whether the answer solved the user's problem). Return:
  - `"total"`: the sum of all request costs;
  - `"by_tenant"` and `"by_route"`: dicts of summed cost;
  - `"cost_per_success"`: total cost divided by the number of successful records, or `None` if there are none.
  Round every amount to 6 decimal places (round the sums, not each step twice).
- `top_spenders(totals, n)`: the `n` largest entries of a dict such as `by_tenant`, as a list of `(name, cost)`, largest first, ties broken by name.

**What if** you only tracked cost per request? A cheaper model that fails twice as often looks like a saving, while the cost of each *solved* problem goes up and unhappy customers retry or call support.
