# Project: Churn Baseline Report

## The real problem
A mobile-data reseller wants to know which customers may cancel next month. Before anyone builds a sophisticated model, the data team must establish how hard the problem really is: what doing nothing scores, whether a simple model beats it, how stable that result is, and whether the pipeline is free of leakage. You produce the evidence and the report the retention manager will read.

## What you build
A folder `m1.1-churn-baseline-report/` in **your solutions repo**.

### Data
`make_data.py` generates a **synthetic** `customers.csv` (seeded, at least 3,000 rows, about 10 to 15% churn). Columns at least: `customer_id`, `month_index` (1 to 6, several rows per customer), `tenure_months`, `monthly_spend`, `support_calls`, `data_used_gb`, `churned_next_month` (0 or 1). Add a deliberate trap column `cancellation_reason_code` that is only filled for churners (target leakage). State in the README that all data is synthetic.

### Pipeline (scikit-learn allowed here)
`pipeline.py` with:
1. A **group-aware, stratified-as-far-as-possible split** by `customer_id` into train and test (fixed seed), plus a unit test proving no customer is on both sides.
2. The trap column is excluded, with a comment and a test that fails if it is ever used.
3. Baselines on the training labels: majority class, and one heuristic rule you invent (for example "more than 3 support calls means churn"), both evaluated on validation data.
4. A real model as a `Pipeline` (scaler plus logistic regression, or similar) so preprocessing is fitted inside each fold.
5. **Grouped 5-fold cross-validation** on the training portion for each of the three predictors, reporting mean and standard deviation of accuracy **and** recall for churners.
6. One final evaluation of the chosen model on the untouched test set.

### Report
`report.md` containing: problem framing (decision, target, unit, metric, why); data summary and class balance; the leakage trap and how you prevented it; a results table (baseline, rule, model; CV mean plus or minus std for accuracy and recall; final test score for the winner); a clear statement of whether the model beats the baselines by more than the noise; an honest limitations paragraph (synthetic data, 6 months only, accuracy versus recall, what you would check before production).

### Tests
At least 8 meaningful pytest tests: seeded reproducibility, group split has no overlap, trap column excluded, majority baseline accuracy equals class share, pipeline never fits on validation rows (for example by checking the scaler's learned mean against the training fold), CV returns k scores, cross-validation spread is computed, and the report generator writes all required sections.

## Out of scope
No hyperparameter search, no deployment, no neural networks.

## Hints
- Reuse your solutions to E01 to E04 for the split, baselines, leak check and folds, or use scikit-learn equivalents and explain the choice.
- `GroupKFold` and `StratifiedGroupKFold` exist in scikit-learn.
- If recall for churners is near zero, your model is behaving like the baseline.
