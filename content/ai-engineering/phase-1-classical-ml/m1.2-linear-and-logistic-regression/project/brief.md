# Project: Loan Default Scorer

## The real problem
A microfinance lender approves small loans using a spreadsheet of rules. They want a model that estimates (a) how much an applicant can comfortably repay each month and (b) the probability of default, and they want the decision threshold to reflect the real cost of mistakes. You build both models yourself from the ground up and validate them against scikit-learn.

## What you build
A folder `m1.2-loan-default-scorer/` in **your solutions repo**.

### Data
`make_data.py` generates a **synthetic** `applicants.csv` (seeded, at least 4,000 rows, about 15 to 20% default). Columns at least: `applicant_id`, `monthly_income_ngn`, `income_ngn_thousands` (an almost exact copy of income, to create collinearity), `loan_amount_ngn`, `tenure_months`, `prior_late_payments`, `monthly_repayment_ngn` (continuous), `defaulted` (0 or 1). Say in the README that the data is synthetic.

### Part A: regression (NumPy)
`regression.py` with `ols_fit`, `ridge_fit` (intercept unpenalised, features standardised with training statistics), `predict_linear`, `r2_score`, `mae`. Fit `monthly_repayment_ngn`. Demonstrate collinearity: bootstrap 200 resamples and show the spread of the two income weights under OLS versus ridge in `report.md`. Include a residual plot `residuals.png` and comment on what it shows.

### Part B: classification (NumPy)
`logistic.py` with a stable `sigmoid`, `log_loss`, `logistic_fit` (L2, intercept unpenalised, standardised inputs), `predict_proba`. Check your fit against `sklearn.linear_model.LogisticRegression` (same L2 strength mapping, explain it): coefficients and test log loss must agree closely, and a test must assert this.

### Part C: decisions
`decision.py` with `expected_cost` and `best_threshold`. Choose the threshold on a validation split (cost of a missed defaulter = 10, cost of a declined good applicant = 1; make both configurable). Report the test cost at your threshold and at 0.5, and the costs of "approve everyone" and "decline everyone".

### Report
`report.md`: framing; data summary; Part A results (MAE, R2, collinearity table, residual comment); Part B results (log loss versus baseline, coefficients as odds ratios with plain-language meaning); Part C results (threshold, confusion counts, costs, trivial strategies); honest limitations (synthetic data, costs assumed, calibration not checked beyond a table you may add, no fairness analysis yet).

### Tests
At least 10 meaningful pytest tests, including: OLS recovers known coefficients, ridge with alpha 0 equals OLS, ridge shrinks, sigmoid is stable at plus or minus 1000, your logistic regression matches scikit-learn, the best threshold falls when the cost of a miss rises, the split is reproducible and leak-free.

## Out of scope
No tree models, no hyperparameter search beyond choosing alpha and the L2 strength on a validation split, no web app.

## Hints
- Reuse your exercise solutions E01 to E04, extending them with standardisation.
- Keep `lr * l2` small.
- Standardise with the training mean and standard deviation only.
