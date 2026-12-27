# E01. SLOs and error budgets

**Scenario.** Kora Assist promises that 99.5% of requests are answered over any 30 days. That promise is a **service level objective (SLO)**. The 0.5% it allows to fail is the **error budget**: room for incidents, risky releases and experiments. Teams spend it on purpose and slow down when it runs low. You write the arithmetic every SLO conversation needs.

Only the Python standard library is needed.

**Task.** In `solution.py`. `slo` is a fraction such as `0.995`.

- `sli(good, total)`: the share of good events, `good / total`, rounded to 6 places; `1.0` if `total` is 0.
- `allowed_bad(slo, total)`: how many bad events the budget allows for `total` events, `round((1 - slo) * total)`.
- `budget_left(slo, good, total)`: the share of the budget not yet spent, `1 - bad / ((1 - slo) * total)`, rounded to 4 places. It can be negative when the budget is overspent. `1.0` if `total` is 0.
- `burn_rate(slo, good, total)`: how fast the budget is being spent: the error ratio divided by `1 - slo`, rounded to 2 places. A burn rate of 1 spends exactly the whole budget over the SLO period; 2 spends it in half the time. `0.0` if `total` is 0.
- `hours_to_empty(slo, rate, period_days=30, spent=0.0)`: at burn rate `rate`, the hours until the budget is gone, given that a share `spent` of it is already used: `period_days * 24 * (1 - spent) / rate`, rounded to 1 place; `None` if `rate` is 0 or less.
- `downtime_minutes(slo, period_days=30)`: the full outage the budget allows in a period, `(1 - slo) * period_days * 24 * 60`, rounded to 1 place.

**What if** your SLO were 100%? There would be no budget: every release, every provider blip and every restart would break the promise, so the only safe plan would be to change nothing. A realistic SLO gives the team permission to move, and a number that says when to stop.
