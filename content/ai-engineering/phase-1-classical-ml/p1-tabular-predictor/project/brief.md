# Project 1: Which customers should we visit?

## The real problem
A company sells solar home kits in Nigeria on monthly instalments. When a payment is missed, the kit often ends up switched off and the customer lost. Field agents can visit **150 customers a month**. A friendly visit fixes faults, agrees a new date and prevents many missed payments.

Today the company visits customers who missed payments recently. You are asked for something better: **on the last day of each month, give us the 150 customers to visit, and tell us whether your list is worth using.**

What the company told you:
- A visit costs ₦2,000.
- If the customer really was going to miss, a visit works 35% of the time and saves about ₦18,000.
- "The export is a bit messy. One branch changed something in the summer."

## What you get
Download both files from **Project files** below and put them in your project folder. Do not edit them.

- `make_data.py` creates `solar_payments.csv` (27,783 rows, January to December 2025). The data is synthetic. It should print data version `146b8c5843ea`. It was made with numpy 2.5.5 and pandas 3.1.2, so use those versions if yours prints something else.
- `check_submission.py` tests your work before you submit. It runs your `train.py` several times and writes `check_report.json`.

| Column | Meaning |
|---|---|
| `row_id`, `snapshot_month`, `customer_id` | One row per customer and month, written on the last day of the month |
| `region`, `agent_id` | Where the customer lives, and their agent |
| `kit_watts`, `monthly_fee_naira`, `months_active` | The kit and the contract |
| `declared_income`, `is_farmer`, `household_size` | What the customer said when signing |
| `missed_last_3`, `days_since_last_payment`, `last_payment_amount` | Payment history |
| `top_ups_90d`, `battery_faults_90d`, `support_calls_90d` | Use and problems in the last 90 days |
| `reminders_sent` | Reminder messages about the next payment |
| `missed_next_payment` | **The target:** 1 if next month's payment was missed |

## What you build
A **public** repository, or a folder `p1-tabular-predictor/` in your solutions repo. A repository of its own looks better to an employer.

1. **`train.py`** runs everything: `python train.py --data solar_payments.csv --out predictions.csv`. It writes one row per customer and month for **November and December**, with the columns `row_id` and `score` (higher means more likely to miss).
2. **Data work.** `DATA_NOTES.md` lists every problem you found (there are at least three, plus one column you must not use), the evidence, and what you did. Your code fixes them with tested functions.
3. **Split by time.** Train on January to August, choose on September and October, then refit on January to October and predict November and December. Explain in the README why a random split would be wrong here.
4. **A baseline and three models.** The baseline is the company's rule: most missed payments first, then most days since the last payment. Then a logistic regression, a random forest and a boosted model, each in one pipeline that takes the cleaned columns. Try a few settings each and log every run in `runs.jsonl` (your Module 1.6 tracker).
5. **Choose honestly.** Compare on the validation months, with an interval for the difference that respects repeated customers. Take the simplest model that is not clearly worse.
6. **Error analysis.** Results by region, by new and old customers, and by month. Read the 20 most confident mistakes. Name at least one group the model serves badly.
7. **The value.** Naira per month from visiting your 150 customers, compared with the rule, and the break-even risk. Say whether all 150 visits are worth making.
8. **`report.md`** (one page, for the manager) and **`MODEL_CARD.md`** (one page, for whoever runs it next). See the two guides.
9. **Tests:** at least 12, including the cleaning functions, the split, that features do not change their input, that an unknown agent and a missing income are handled, and that the test months do not influence the pipeline.

## The numbers to beat
All on November and December, measured as average precision:

| | Average precision |
|---|---|
| The company's rule | 0.539 |
| **Needed to pass the check** | **0.579** |
| Reference solution (a logistic regression) | 0.597 |
| With the forbidden column | 0.906 |

The reference is not a ceiling. A score far above it almost always means a leak. Most of the marks are for the work around the score.

## Before you submit
1. Run `python check_submission.py` until every check passes, and commit `check_report.json`.
2. Clone your repository into a new, empty folder, follow your own README, and run it again.
3. Do not commit `solar_payments.csv`. The script creates it.

## Out of scope
Deep learning, a web app, deployment, large searches over settings, and data from other sources.

## Hints
- Compare `last_payment_amount` with `monthly_fee_naira`, by region and month.
- Count rows per customer and month before and after you clean the text columns.
- A fault that nobody reported may say more than a fault that was reported.
- Farming income follows the calendar.
- The rule is strong. If your first model loses to it, your features are missing something the rule already has.
