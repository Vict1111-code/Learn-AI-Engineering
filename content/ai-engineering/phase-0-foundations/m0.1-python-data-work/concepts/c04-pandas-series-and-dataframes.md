---
id: c04
title: pandas, Series and DataFrames
minutes: 45
---

## In plain words

A DataFrame is a spreadsheet that Python understands. Every column has a name and holds one kind of value: dates, branch names, amounts. One column on its own is a Series. Instead of going row by row like a cashier counting notes, you ask questions of whole columns: the total per branch, only the sales in March. The one thing to remember: give every column a clear name, and let pandas do the walking through the rows.

## Concept

When you work with tabular data such as spreadsheets or database tables, pandas is the standard Python tool. Its central object is the **DataFrame**: a table where each column has a name and its own dtype, and each row has an index label. One column is a **Series**. Where NumPy arrays are anonymous grids of numbers, a DataFrame knows what its columns mean, which makes it the natural container for real data.

pandas reads and writes many formats through functions that start with `read_` and `to_` (CSV, Excel, SQL, JSON, Parquet and more). And just like NumPy, you rarely loop over rows: column operations work on the whole column at once.

## Deep dive

**Selecting.** `df["price"]` returns a Series. `df[["name", "price"]]` returns a smaller DataFrame. For rows, `df.loc[label_or_mask, columns]` selects by label or by a boolean mask, and `df.iloc[position]` selects by integer position. Filtering is the same mask idea as in NumPy: `df[df["price"] > 100]`.

**New columns.** `df["total"] = df["price"] * df["qty"]` creates a column from other columns, row by row, without a loop. String columns have a `.str` accessor (`df["name"].str.strip().str.lower()`), date columns have a `.dt` accessor (`df["date"].dt.month`).

**Split, apply, combine.** `df.groupby("product")["total"].sum()` splits the table into groups, applies the sum to each group and combines the results. It is the pandas version of SQL's `GROUP BY`. You can aggregate several ways at once with `.agg(["sum", "mean", "count"])`, or name the outputs: `.agg(revenue=("total", "sum"), orders=("total", "count"))`.

**Combining tables.** `pd.merge(left, right, on="key", how="left")` is the join. `how="left"` keeps every row of the left table, filling gaps with `NaN`. A join on a column that has duplicates in both tables multiplies rows, which is a classic cause of inflated totals; check `len()` before and after.

**Index alignment.** pandas aligns Series by index label when you combine them. This is powerful and surprising: adding two Series with different indexes gives `NaN` for labels that appear in only one. When your data comes out full of `NaN`, check the indexes first.

**Copies and chained assignment.** Avoid writing `df[df.a > 1]["b"] = 0`. It may modify a temporary copy and leave your data unchanged. Use `df.loc[df.a > 1, "b"] = 0`, which names the rows and column in one step.

## Technical example

```python
import pandas as pd

sales = pd.DataFrame({
    "product": ["rice", "beans", "rice", "oil", "beans", "oil"],
    "branch":  ["Otukpo", "Otukpo", "Makurdi", "Makurdi", "Makurdi", "Otukpo"],
    "qty":     [10, 4, 7, 3, 9, 5],
    "price":   [1200.0, 900.0, 1250.0, 2400.0, 880.0, 2350.0],
})

sales["total"] = sales["qty"] * sales["price"]

by_product = (
    sales.groupby("product")
    .agg(revenue=("total", "sum"), orders=("total", "count"))
    .sort_values("revenue", ascending=False)
)

branches = pd.DataFrame({"branch": ["Otukpo", "Makurdi"], "manager": ["Ada", "Tunde"]})
report = sales.merge(branches, on="branch", how="left")
print(report.groupby("manager")["total"].sum())
```

## Real-life scenario

A wholesaler records every sale in a spreadsheet, and at the end of the month the owner wants to know which product earns the most and which branch manager is responsible for the best branch. In a spreadsheet that is a long afternoon of pivot tables. With pandas it is the group-and-merge code above, and, crucially, it is repeatable: next month she reruns the script on the new file.

What goes wrong if the branch name is spelled `"Otukpo"` in one row and `"otukpo "` in another? The groupby treats them as two different branches, one manager is missing from the join, and sales silently fall into a `NaN` row. The report totals no longer match the cash in the till. The cure is the cleaning you will study in the next lesson: normalize text before you group or join, and compare totals before and after.

*What if she keeps doing it by hand in the spreadsheet?* Each month a different pivot is built slightly differently, two months are no longer comparable, and a mistyped formula goes unnoticed. A script gives the same answer to the same data every time, and leaves a record of how the number was made.

## Common mistakes

- Looping with `iterrows()` to build a new column that a single vectorized expression would produce.
- Chained assignment (`df[mask]["col"] = value`) that silently changes nothing.
- Joining on non-unique keys and inflating totals. Always compare row counts and sums before and after a merge.
- Forgetting that `groupby` drops rows whose key is `NaN` by default.

## Check yourself

1. What is the difference between `loc` and `iloc`?
2. Write the pandas expression for "total revenue per branch, largest first".
3. A left join returns more rows than the left table had. What is the most likely cause?
4. Why can adding two Series produce `NaN` even when neither has missing values?
