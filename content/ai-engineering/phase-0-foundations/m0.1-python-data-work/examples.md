# Worked examples: Python for data work

## Example 1. Loop versus vectorized, with real numbers

Timing a doubling of one million numbers shows the gap on your own machine.

```python
import numpy as np, time
a = np.arange(1_000_000, dtype="float64")

t = time.perf_counter(); b = [x * 2 for x in a.tolist()]; loop = time.perf_counter() - t
t = time.perf_counter(); c = a * 2;                         vec = time.perf_counter() - t
print(f"loop {loop:.4f}s  vectorized {vec:.4f}s")
```

Run it and write down your own ratio. The exact numbers depend on your machine, which is why you measure instead of trusting a blog post.

**Scenario: month-end report.** A shop with 500 branches runs a price update script every night. At 5 seconds per branch with loops, the job takes about 40 minutes and sometimes overlaps with morning opening. Vectorized, the same logic takes seconds, and the report is ready before the first customer. *What if the job overruns?* Branches open with yesterday's prices and the cashier charges the wrong amount.

## Example 2. A silent shape bug

```python
import numpy as np
prices = np.array([100.0, 200.0, 300.0])      # 3 products
rates  = np.array([1.0, 0.5, 2.0])            # 3 currencies
print(prices * rates)                         # [100. 100. 600.]  looks fine, is WRONG
print(prices[:, None] * rates[None, :])       # the intended 3x3 table
```

The first line pairs product 1 with currency 1 only. No error is raised. A report built on it would be wrong and look right.

## Example 3. The join that inflated revenue

```python
import pandas as pd
sales = pd.DataFrame({"branch": ["A", "B"], "total": [100, 200]})
managers = pd.DataFrame({"branch": ["A", "A", "B"], "manager": ["Ada", "Chi", "Tunde"]})  # A is listed twice
m = sales.merge(managers, on="branch")
print(m["total"].sum())   # 400, but the real total is 300
```

**Scenario.** A new manager was added for branch A without removing the old one. Revenue for A is counted twice. The owner sees 33% more revenue than the bank received. *What would have caught it?* A one-line check: `assert len(m) == len(sales)` after a left join.

## Example 4. Choosing how to treat missing prices

| Choice | When it is right | Danger |
|---|---|---|
| Drop the row | The price is needed for every use of the row | Revenue shrinks and nobody notices |
| Fill with 0 | Item was a free sample | Looks like a giveaway, hides data loss |
| Fill with product median | Price is a known constant per product | Invents data; flag it with a column |
| Keep as NaN and count | You are not sure | Downstream code must handle NaN |

There is no universal answer. The professional move is to pick one, write it down in `DECISIONS.md` and report the count.
