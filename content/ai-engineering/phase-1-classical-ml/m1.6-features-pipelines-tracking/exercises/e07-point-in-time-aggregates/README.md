# E07. Count the past, not the future

**Scenario.** A savings app in Kumasi predicts on the 30th of each month which customers will stop using it. Lesson 1 says a count of recent events is often the best feature: how many top-ups in the last two weeks, how much, how long since the last one. It also says the classic trap: compute those numbers with rows from **after** the prediction day and the model looks brilliant in testing and useless in production. Here you write the group-by yourself and put the cutoff in the one place where it belongs.

**Task.** Plain Python (no pandas).

- `group_agg(values, groups)`: `{group: {"min", "max", "mean", "count"}}` over the values of each group, with the groups in sorted order and floats for min, max and mean. Raise `ValueError` if the lists differ in length. This is `groupby().agg(["min", "max", "mean", "count"])` without pandas.
- `customer_features(transactions, cutoff, window_days)`: `transactions` is a list of `(customer, day, amount)` in any order, with whole-number days.
  - Use only rows with `day < cutoff`: the prediction is made at the start of `cutoff`, so that day is already the future.
  - A customer appears in the result only if they have at least one such row, and customers come in sorted order.
  - For the rows with `cutoff - window_days <= day < cutoff`: `count`, `total`, `mean` and `max` of the amounts (floats; `0.0` when there are none, and `count` `0`).
  - `days_since_last` is `cutoff` minus the day of the customer's **latest** row before the cutoff, whether or not it is inside the window.
  - Raise `ValueError` if `window_days <= 0`. Do not change the input.

**Why this is a piece of the project.** Lesson 1's rule "only use what is known at prediction time" is a test in the Leak-Proof Training Pipeline. With the cutoff as an argument, that test becomes easy: move the cutoff and check that no later row changes a feature.

**What if** you forget `day < cutoff` and use `day <= cutoff`? On the 30th, the customer who topped up ₦9,000 *that morning* already has a big feature. Churn models built like this score very well on old data, because the model sees the activity it is meant to predict.

**What if** a customer has no rows inside the window? That is information, not a gap: "nothing in two weeks" is often the strongest sign of leaving. Give them zeros and a large `days_since_last`, not a missing value.

*Adapted from the 01 Edu subject [Data wrangling with Pandas, exercise 5](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/data-wrangling-with-pandas), rewritten for this course.*
