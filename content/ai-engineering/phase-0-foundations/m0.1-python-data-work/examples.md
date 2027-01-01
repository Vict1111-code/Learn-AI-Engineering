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

It prints:

```text
[100. 100. 600.]
[[100.  50. 200.]
 [200. 100. 400.]
 [300. 150. 600.]]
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

It prints:

```text
400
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

## Example 5. Gaps in a class register

A teacher in Otukpo records two tests for six students. Some students were absent for test 1, and the school rule is: if test 1 is missing, use test 2 for the report. The rule fits in one line with a mask and `np.where`, with no loop and no `if`.

```python
import numpy as np

# test 1 and test 2 for six students; NaN means "absent on the day"
marks = np.array([[12.0, 14.0],
                  [np.nan, 11.0],
                  [17.0, 15.0],
                  [np.nan, np.nan],
                  [9.0, 13.0],
                  [np.nan, 16.0]])

first = marks[:, 0]
missing = np.isnan(first)
report = np.where(missing, marks[:, 1], first)
print("missing test 1:", int(missing.sum()))
print("used for the report:", report)
print("still missing:", int(np.isnan(report).sum()))
print("class mean, gaps left out:", round(float(np.nanmean(report)), 2))
print("class mean with plain mean:", np.mean(report))
```

It prints:

```text
missing test 1: 3
used for the report: [12. 11. 17. nan  9. 16.]
still missing: 1
class mean, gaps left out: 13.0
class mean with plain mean: nan
```

`np.where(condition, a, b)` reads like a sentence: where the condition is true take `a`, otherwise take `b`. The fourth student missed both tests, so the gap survives, and that is honest. The plain `np.mean` answers `nan`: one missing value poisons the whole average, which is loud, and loud is good.

**Scenario.** The report cards are printed from `report`. *What if* the teacher had filled the gaps with 0 instead? Three students would get a mark they never earned, the class mean would drop, and nobody could tell afterwards which zeros were real.

## Example 6. Which branches are behind this month?

A pharmacy chain has a sales table with one row per sale. The manager wants the total per branch for March, and the branches that are under their target. Everything is done on whole columns.

```python
import pandas as pd

sales = pd.DataFrame({
    "branch": ["Jos", "Aba", "Jos", "Ilorin", "Aba", "Jos", "Ilorin"],
    "month":  ["2026-03", "2026-03", "2026-03", "2026-03", "2026-04", "2026-03", "2026-03"],
    "amount": [12_000, 30_500, 8_000, 4_500, 22_000, 15_000, 6_000],
})
target = {"Jos": 30_000, "Aba": 25_000, "Ilorin": 15_000}

march = sales[sales["month"] == "2026-03"]
totals = march.groupby("branch")["amount"].sum()
behind = totals[totals < totals.index.map(target)]
print(totals.to_dict())
print("behind:", behind.index.tolist())
print("rows used:", len(march), "of", len(sales))
```

It prints:

```text
{'Aba': 30500, 'Ilorin': 10500, 'Jos': 35000}
behind: ['Ilorin']
rows used: 6 of 7
```

The April sale in Aba was left out by the mask before the grouping. `totals.index.map(target)` looks up each branch's target, so the comparison is still one line for every branch.

**Scenario.** The area manager visits the branches in `behind` first. *What if* a new branch, Enugu, opens and nobody adds it to `target`? Its target becomes `NaN`, the comparison `< NaN` is always false, and Enugu is never "behind", however little it sells. A careful report checks that every branch has a target before it compares.

## Example 7. One cleaning step and its test

Prices arrive as text from phone notes: `"₦1,200"`, `" 850 "`, `"free"`, empty. The cleaning step is a small pure function, and its test is a handful of values chosen on purpose, each for one reason.

```python
import math

import pandas as pd


def clean_price(raw: pd.Series) -> pd.Series:
    """Text to float. Anything that is not a number becomes NaN, never 0."""
    text = raw.astype("string").str.replace("₦", "", regex=False)
    text = text.str.replace(",", "", regex=False).str.strip()
    return pd.to_numeric(text, errors="coerce").astype(float)


raw = pd.Series(["₦1,200", " 850 ", "free", None, "12.50"])
out = clean_price(raw)
print(out.tolist())
print("could not read:", int(out.isna().sum()))

# the test: each value is there for one reason
assert out[0] == 1200.0          # symbol and thousands separator
assert out[1] == 850.0           # spaces
assert math.isnan(out[2])        # a word is not a price
assert raw[0] == "₦1,200"        # the input was not changed
print("all checks passed")
```

It prints:

```text
[1200.0, 850.0, nan, nan, 12.5]
could not read: 2
all checks passed
```

The function reads nothing from disk, prints nothing and changes nothing outside itself, so the test needs no files. The count of values it could not read goes into the project's report.

**Scenario.** Next month a trader writes `"1.200"` with a dot as the thousands separator. *What if* nobody notices? The price becomes 1.2 naira, a thousand times too small, and no error is raised. Add that value to the test the day you see it, so the same surprise can never come back silently.
