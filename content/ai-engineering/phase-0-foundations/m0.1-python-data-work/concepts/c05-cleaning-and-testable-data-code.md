---
id: c05
title: Cleaning data and writing testable data functions
minutes: 45
---

## In plain words

Raw data is like beans from the market: there are stones, chaff and a few spoilt beans mixed in. Cleaning is picking them out before you cook, and writing down how many stones you removed. Each cleaning step should be a small function that takes a table and gives back a new one, like a sieve that does one job. A small sieve is easy to test: pour in a handful of beans you chose on purpose and look at what comes out. The one thing to remember: count before you change anything, and test every step with a tiny table.

## Concept

Real data is messy. Prices carry currency symbols and thousands separators, dates come in three formats, names have trailing spaces and different capitalization, rows are duplicated and values are missing. Models trained on dirty data learn the dirt. **Data cleaning** is the work of turning raw input into a trustworthy table, and **testable data code** is how you make sure your cleaning does what you think it does, today and after every future change.

The professional habit is to write each cleaning step as a small **pure function**: a function that takes a DataFrame (or a Series) and returns a new one, without reading files, printing or changing global state. Pure functions are easy to test, easy to reorder and easy to reuse.

## Deep dive

**A cleaning checklist.** Work through the same questions on every dataset:

1. *Types*: are numbers stored as text? `pd.to_numeric(series, errors="coerce")` converts and turns unparseable values into `NaN` so you can count them. Dates: `pd.to_datetime(series, errors="coerce", format=...)`. Prefer an explicit `format` when you know it, because guessing formats can misread day and month.
2. *Text*: strip whitespace, unify case, remove symbols. `s.str.strip().str.lower()`, and `s.str.replace(r"[^\d.]", "", regex=True)` to keep only digits and the dot in a price string.
3. *Missing values*: first count them (`df.isna().sum()`), then decide per column. Dropping rows, filling with a constant, or filling with a statistic are all choices with consequences; write the choice down.
4. *Duplicates*: `df.duplicated()` shows them, `df.drop_duplicates(subset=[...])` removes them. Decide what "the same record" means (all columns, or just an order ID).
5. *Impossible values*: negative quantities, future dates, prices of zero. Flag them, count them, then decide whether to drop or repair.
6. *Categories*: a column that should have 5 distinct values but has 40 usually has spelling variants. `value_counts()` reveals them; a mapping dictionary fixes them.

**Never silently drop.** After each step record how many rows were affected. A cleaning pipeline that returns a small "report" of counts (rows removed, values repaired) lets you notice when a new data file behaves differently.

**Pure functions and types.** Add type hints (`def clean_price(s: pd.Series) -> pd.Series`) and copy before changing (`df = df.copy()`) so the caller's data never changes behind their back. A function that both modifies its input and returns a value is a bug waiting to happen.

**Testing with pytest.** A test is a function whose name starts with `test_`. It builds a tiny input, calls your function and uses `assert` to compare with the expected output. For pandas use `pd.testing.assert_series_equal` and `assert_frame_equal`, which compare values, dtypes and indexes and give readable failures. Test the edge cases, not only the happy path: an empty table, a value with spaces, a value that cannot be parsed.

## Technical example

```python
import pandas as pd

def clean_price(s: pd.Series) -> pd.Series:
    """'₦1,200.50' -> 1200.5 ; unparseable -> NaN."""
    text = s.astype("string").str.replace(r"[^\d.]", "", regex=True)
    return pd.to_numeric(text, errors="coerce")

def normalize_name(s: pd.Series) -> pd.Series:
    return s.astype("string").str.strip().str.lower()

# tests/test_clean.py
def test_clean_price_handles_symbols_and_garbage():
    raw = pd.Series(["₦1,200.50", " 900 ", "n/a"])
    got = clean_price(raw)
    expected = pd.Series([1200.5, 900.0, float("nan")], dtype="float64")
    pd.testing.assert_series_equal(got, expected, check_names=False)
```

## Real-life scenario

A shop owner types sales into a phone note for three months and sends you the file. Prices read `₦1,200`, `1200` and `1.2k`. Dates read `03/04/2026` (is that 3 April or 4 March?). The same customer appears as `Ngozi`, `ngozi ` and `NGOZI`. If you load this straight into a chart, the totals are wrong and nobody can tell why.

You clean it step by step and keep a count. You find 14 duplicated order lines, 9 negative quantities (returns, not errors) and 6 prices you cannot parse. You ask the owner about the ambiguous dates instead of guessing, because a wrong guess moves a sale into the wrong month and changes the monthly report. Your tests lock in the decisions: returns are kept as negative sales, duplicates are removed by order ID. Next month's file gets the same treatment in seconds, and when it contains a new kind of mess the tests and the counts tell you.

*What if you clean without tests or counts?* The next file arrives with a new kind of mess (say, prices written as `1.2k`), the function quietly turns them all into `NaN`, and the month's revenue drops by a fifth. Without a count of what was changed, the drop looks like a real business problem and the owner makes decisions on a data bug.

## Common mistakes

- Cleaning by hand in a notebook with no record of what changed. You cannot repeat it and nobody can review it.
- Using `errors="coerce"` and then never counting the new `NaN`s.
- Guessing the date format. State it, or ask.
- Writing a cleaning function that mutates its input.
- Testing only the example that already works.

## Check yourself

1. What does `pd.to_numeric(s, errors="coerce")` do with `"abc"`, and why is it usually followed by a count of `NaN`s?
2. Why should a cleaning function copy its input?
3. Name three edge cases you would test for a function that parses prices.
4. When is dropping rows with missing values a bad idea?
