# E01. Prices with tax, without a loop

**Scenario.** A provision shop stores prices in naira in a NumPy array. Some prices are missing (`nan`).
Management wants every price with 7.5% VAT added, rounded to the nearest naira, and wants missing prices left as `nan` (not turned into zero, because zero would look like a free item).

**Task.** Implement `add_vat(prices, rate=0.075)` in `solution.py`.

- Return a new array. Do not change the input.
- No Python loops.
- Round to 0 decimals. Keep `nan` as `nan`.

**Why this is a piece of the project.** The Market Sales Cleaner needs a tax column; this is the vectorized version of it.

**What if** you wrote `prices *= 1.075` inside the function? The caller's array would change behind their back.
