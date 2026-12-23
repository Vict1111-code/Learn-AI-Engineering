# Project: Tabular Showdown

## The real problem
A subscription company asks which model to use for predicting cancellations. Different team members swear by logistic regression, a single tree, a forest or boosting, and nobody has compared them fairly. You run a proper bake-off and tell the company which model to ship, what to watch for, and how much better it is than the baselines.

## What you build
A folder `m1.3-tabular-showdown/` in **your solutions repo**.

### Data
`make_data.py` generates a **synthetic** `subscribers.csv` (seeded, at least 5,000 rows, about 15% cancel). Columns at least: `subscriber_id`, `tenure_months`, `monthly_price`, `support_tickets_90d`, `logins_30d`, `plan_changes`, `discount_active`, `cancelled_next_month`, plus one deliberately useless high-cardinality column `random_code` (about 1,000 distinct values). Build in at least one nonlinear effect and one interaction (for example, a price increase only matters for short-tenure customers). State in the README that the data is synthetic.

### Part A: from scratch (NumPy)
`trees.py` with `gini`, `best_split`, `build_tree`, `predict_tree` (your E01 and E02, extended with an optional `min_samples_leaf`). A test must show that your tree and `sklearn.tree.DecisionTreeClassifier(criterion="gini")` give the same predictions on a small, tie-free dataset with the same depth limit, and explain in the README any tie-breaking difference you saw.

### Part B: the bake-off
`compare.py` evaluates on the **same** grouped, stratified folds (k of at least 5, grouped by `subscriber_id` if there are repeated rows): majority baseline, one heuristic rule you invent, regularised logistic regression (with a scaler inside a Pipeline), a depth-limited decision tree, a random forest, and `HistGradientBoostingClassifier` with early stopping. Tune at most two settings per model on inner validation data only. Report mean and standard deviation of **log loss, recall for cancellers and accuracy** for each model.

### Part C: the traps
1. **Extrapolation check:** train on the lower 70% of `tenure_months` and test on the top 30%, for the logistic model and for the forest. Report the metric gap and explain it.
2. **Importance check:** for the forest, show impurity importance and permutation importance (on held-out rows). The `random_code` column must be called out. State what the two disagree about.

### Report
`report.md`: framing; data summary; results table (model, mean plus or minus std for the three metrics); which model you would ship and why, using the *simplest model within noise of the best* rule; the extrapolation and importance findings; an honest limitations paragraph (synthetic data, costs not modelled, calibration not checked).

### Tests
At least 10 meaningful pytest tests, including: seeded reproducibility, grouped folds never share a subscriber, your tree matches scikit-learn on the toy case, the useless column does not rank in the top two by permutation importance, early stopping does not use test rows, and the report generator writes every section.

## Out of scope
No deep learning, no hyperparameter search beyond two settings per model, no deployment.

## Hints
- Reuse your exercise code for `best_split` and `build_tree`.
- Use the same fold object for every model.
- Keep the forest's `random_state` fixed when you compare.
