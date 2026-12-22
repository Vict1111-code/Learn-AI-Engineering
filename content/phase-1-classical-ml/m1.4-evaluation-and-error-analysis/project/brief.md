# Project: Model Report Card

## The real problem
A telecom company has two churn models and wants to know one thing: **is the new one safe to put in front of the retention team?** Your job is not to build a better model. It is to evaluate the two models properly and write the report card that lets a manager decide, including the places where the model should not be trusted.

## What you build
A folder `m1.4-model-report-card/` in **your solutions repo**.

### Data and models
`make_data.py` generates a **synthetic** dataset (seeded, at least 8,000 rows, about 8% churn) with columns at least: `customer_id`, `tenure_months`, `monthly_charge`, `support_calls_90d`, `contract_type` (3 values), `region` (4 values, one small region of about 5% of rows), and `churned_next_month`. Plant **two** problems on purpose and document them in your README (the grader will check you found them): (1) one region where the relationship between features and churn is different, and (2) about 10% label noise concentrated in one contract type. `models.py` trains **model A** (regularised logistic regression in a Pipeline) and **model B** (`HistGradientBoostingClassifier` trained for many rounds without early stopping, so that it is overconfident). Use a train, validation and test split; the test set is touched only for the final report.

### Part A: from scratch
`metrics.py` with `confusion_counts`, `precision`, `recall`, `f_beta`, `roc_auc` (rank-based), `brier_score`, `reliability_bins`, `expected_calibration_error`, `bootstrap_ci`, `slice_report` (your exercise code, cleaned up). A test must show each of your functions agrees with scikit-learn's version on random data.

### Part B: the report card (`report.py` writes `report.md`)
1. **Headline table** for both models on the test set: accuracy, precision, recall, F1, ROC AUC, average precision and Brier score, each with a 95% bootstrap interval and the number of test rows and positives.
2. **Threshold choice.** State a cost for a missed churner and for a wasted retention offer (invent reasonable numbers and label them as assumptions). Choose the threshold on the **validation** set that minimises expected cost, then report the test-set precision, recall and cost at that threshold, and compare with the default 0.5.
3. **Calibration.** Reliability table and ECE for both models, a calibrated version of model B (isotonic, fitted without using test rows), and a sentence on whether the probabilities can be used for pricing.
4. **Paired comparison.** Paired bootstrap interval for the difference between A and B on one metric of your choice, and a plain-language verdict.
5. **Slices.** Slice report by `region` and by `contract_type` with counts, the share of errors against the share of rows for each slice, and an interval for the worst slice. Identify both planted problems.
6. **Error buckets.** Read the 30 most confident wrong predictions of the chosen model, name at least three buckets with counts, and say what you would do about each.
7. **Decision.** One paragraph: ship, ship with conditions, or do not ship, with the evidence.

### Tests
At least 10 meaningful pytest tests, including: seeded reproducibility, each from-scratch metric matches scikit-learn, bootstrap interval contains the point estimate, calibration is fitted without test rows, the chosen threshold is selected from validation rows only, the slice report counts sum to the number of test rows, and the report contains every section.

## Out of scope
No model search, no deployment, no fairness audit beyond the slices above.

## Hints
- Plant the problems by editing the generating rule for one region and by flipping labels for one contract type before you split.
- Pick the threshold on validation rows only; the test set is for reporting.
- Write the report generator last, and make it fail loudly if a section is empty.
