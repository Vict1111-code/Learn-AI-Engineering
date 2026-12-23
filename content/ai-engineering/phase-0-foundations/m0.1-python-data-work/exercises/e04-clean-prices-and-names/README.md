# E04. Clean the notebook

**Scenario.** A shop owner typed sales into a phone note. Prices look like `₦1,200`, `1200`, ` 900.50 `, or `n/a`. Customer names look like `Ngozi`, `ngozi ` and `NGOZI`.

**Tasks.** In `solution.py` implement two pure functions:

1. `clean_price(s: pd.Series) -> pd.Series` returns a `float64` Series with the same index. Keep digits and the dot only. Anything that cannot be parsed becomes `NaN`.
2. `normalize_name(s: pd.Series) -> pd.Series` strips whitespace and lowercases. Missing values stay missing.

Do not mutate the input.

**What if** you skip step 2 and group by name? `Ngozi` and `ngozi ` become two customers and her total is split. Your report is wrong and nothing warns you.
