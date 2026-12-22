# Project: Delivery Cost Estimator

## The real problem
A small courier company quotes delivery prices by phone, which is slow and inconsistent. They have records of past deliveries (distance in km and final cost in naira). You will build a tool that learns price per kilometre and a fixed dispatch fee from the history, quotes new deliveries, and tells the owner honestly how reliable the quote is.

## What you build
A folder `m0.4-delivery-cost-estimator/` in **your solutions repo**.

### Data
`make_data.py` generates a **synthetic** `deliveries.csv` (seeded, reproducible, at least 300 rows, columns `distance_km,cost_ngn`). Choose true parameters yourself, add realistic noise, and include a few deliberate outliers (for example 5 deliveries with a much higher cost). State clearly in the README that the data is synthetic.

### Model (NumPy only: no scikit-learn)
`estimator.py` with:
1. `fit_line_gd(x, y, lr, steps)` implementing gradient descent for `cost = w * distance + b`, with feature standardisation inside and parameters returned in original units. It must also return the loss history.
2. `fit_line_closed_form(x, y)` using the least-squares formula (write the formula yourself, do not call `np.polyfit`).
3. `predict(w, b, x)`.
4. `numeric_grad` and a test that checks your analytic gradient against it.
5. Metrics: MSE, MAE and R² implemented by hand.

### Analysis script
`analyze.py` reads the CSV, fits both ways, and writes `report.md` containing: the learned price per km and fixed fee next to the true values used to generate the data; both methods' parameters and the difference (they must agree closely); MAE in naira on a held-out 20% test split (split with a fixed seed); a loss curve figure `loss.png`; a **residual analysis**: the five largest errors and what they have in common; an honest paragraph (5 to 8 sentences) on when the quote should not be trusted, referring to the outliers, to distances outside the training range, and to the fact that the data are synthetic.

### Tests
At least 8 pytest tests: gradient check passes, GD matches closed form within tolerance on clean data, perfect line is recovered, a learning rate that is far too high is detected (loss history increases or the function raises a clear error), predict shapes, metrics on known small inputs, and the train/test split is reproducible.

## Out of scope
No web app, no multi-feature models.

## Hints
- Reuse exercises E02 and E04.
- Plot the loss before believing anything.
