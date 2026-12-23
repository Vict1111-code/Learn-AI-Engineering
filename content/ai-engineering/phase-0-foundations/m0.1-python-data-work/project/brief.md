# Project: Market Sales Cleaner

## The real problem
Small traders keep their records in phone notes and WhatsApp exports. At month end the owner cannot answer simple questions (which product earns most, which branch is behind, how much was returned) because the data is inconsistent. A tool that turns the raw file into a trusted table, and tells the owner exactly what it changed, saves hours every month and removes arguments about "whose number is right".

## What you build
A small Python package and command-line tool, `salesclean`, in **your solutions repo** under `m0.1-market-sales-cleaner/`.

```
python -m salesclean data/raw_sales.csv --out out/clean_sales.csv --report out/report.json
```

### Input
`data/raw_sales.csv` is **synthetic data you generate yourself** with `data/make_raw_sales.py` (included as a script in the repo you create; it must be seeded so the file is reproducible). Include on purpose: price strings with currency symbols and commas, mixed case and padded branch/product names, duplicated order lines, missing prices, negative quantities that are genuine returns, and dates in `DD/MM/YYYY` format. At least 500 rows.

### Required behaviour
1. Parse dates with an explicit format. Rows with unparseable dates are kept in a separate `rejected.csv` with a `reason` column. They are never silently dropped.
2. Clean price (numbers only), normalise product and branch names, remove exact duplicate order lines by `order_id`.
3. Keep negative quantities as returns and add a boolean column `is_return`.
4. Produce `clean_sales.csv` with columns: `order_id, date, branch, product, qty, price, total, is_return`.
5. Produce `report.json` with counts: rows_in, rows_out, duplicates_removed, prices_unparseable, dates_rejected, returns, plus total revenue before and after, and the difference explained.
6. Cleaning steps are pure functions in `salesclean/clean.py` with type hints. I/O only in `salesclean/cli.py`.

### Tests (pytest)
At least 8 tests, including: an empty file, a file with only bad rows, a price with a currency symbol, a duplicate order line, and a test that the report counts add up (`rows_in == rows_out + duplicates_removed + dates_rejected`).

### Written part
`README.md` explaining how to run it, and a short `DECISIONS.md` (10 lines max) justifying: how you treat missing prices, why returns are kept, and how you decided what counts as a duplicate.

## Out of scope
No dashboards, no databases, no web UI.

## Hints
- Review lessons c04 and c05. Reuse the functions you wrote in exercises E04 and E05.
- Count first, then change. Every removal gets a number in the report.
