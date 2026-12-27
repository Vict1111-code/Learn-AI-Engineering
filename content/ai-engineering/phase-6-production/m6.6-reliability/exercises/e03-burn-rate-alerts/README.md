# E03. Alerts that page for real harm

**Scenario.** An alert on "errors above 1% in the last 5 minutes" pages someone at 3 a.m. for one bad minute and stays quiet through a day of 2% errors that eats half the month's budget. Google's SRE Workbook recommends **burn-rate alerts** instead: page when the error budget is being spent fast, measured over a long window (so it matters) and a short window (so the alert stops soon after the problem does). Slow burns open a ticket instead of waking anyone.

Only the Python standard library is needed.

**Task.** In `solution.py`. `series` is a list with one `{"good": int, "total": int}` per minute.

- `burn(series, end, minutes, slo)`: the burn rate over the `minutes` minutes ending at minute `end` (inclusive), using as many minutes as exist if the series is shorter: `(bad / total) / (1 - slo)`, rounded to 2 places; `0.0` if `total` is 0.
- `RULES`: keep the list given in the starter: `(severity, long_minutes, short_minutes, rate)`.
- `fires(series, minute, slo=0.995, rules=RULES)`: the most severe alert that fires at `minute`: `"page"` if any page rule has both its long and short window burn at or above its rate, else `"ticket"` if a ticket rule does, else `None`.
- `alerts(series, slo=0.995, rules=RULES)`: walk every minute and return the alerts as a list of `{"severity", "start", "end"}`, one per run of consecutive minutes in which `fires` returns the same severity. When the severity changes, the old alert ends and a new one starts.

**What if** you only used the long window? After a 20-minute outage, the one-hour burn stays high for most of an hour, and the page keeps firing long after the service has recovered. The short window is what lets the alert end.
