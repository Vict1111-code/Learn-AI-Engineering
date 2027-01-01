# E06. Will this month's bill pass the budget?

**Scenario.** Lumen Lighting pays Kora a fixed fee that covers $2,000 of model spend a month. On day 10, finance asks whether Lumen will stay inside it. The old forecast took the average day so far and multiplied by 31: about $1,525, "no problem". But Lumen's spend grows every day as more shops switch on the assistant, and an average ignores the direction. You fit a straight **trend line** through the days so far, continue it to the end of the month, and say how well a line fits at all.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`. Day `x` is the position in the list: 0 for the first day, 1 for the second, and so on.

- `fit_line(values)`: the least-squares line `y = slope * x + intercept` through the points `(0, values[0]), (1, values[1]), ...`. Return `(slope, intercept)` as floats, not rounded. `slope = Σ(x − x̄)(y − ȳ) / Σ(x − x̄)²` and `intercept = ȳ − slope · x̄`. Fewer than two values raise `ValueError`.
- `pearson(values)`: the Pearson correlation between day number and value, from −1 to 1. If every value is the same, return `0.0` (there is no trend to measure). Fewer than two values raise `ValueError`.
- `forecast_month(daily_costs, days_in_month, budget)`: the actual spend so far plus the line's value for every remaining day (`x = len(daily_costs)` up to `days_in_month − 1`), where a day the line puts below zero counts as zero. Return `{"slope", "intercept", "r", "projected_total", "over_budget"}` with slope, intercept and r rounded to 4 places, the total to 2 places, and `over_budget` true if the unrounded total is above the budget. More days than the month has raise `ValueError`.

**Why this is a piece of the project.** The budgets of exercise 4 stop a runaway night. This forecast warns two weeks early that a customer is growing out of their plan, which is a conversation for the account manager, not an outage. In the project's `REPORT.md`, say how your changes move the month's projection.

**What if** `r` is close to 0? Then a straight line does not describe the spend: it jumps around, or it had one strange day. Do not trust the projection; look at the days. A forecast should always come with a number that says how much to believe it.

**What if** there was one runaway day, like the loop in exercise 4? A single day of $900 tilts the whole line, and the forecast says the month will cost a fortune. Look for such days first (with exercise 4's guard they should not happen), and fit the line without them.

*Adapted from the 01 Edu subject [linear-stats](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/04-Algorithm/linear-stats), rewritten for this course.*
