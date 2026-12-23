# E01. Least squares by hand
**Scenario.** A courier company wants to estimate how long a delivery takes from three things: distance in km, number of stops and parcel weight in kg. A linear model is the right first tool: fast, explainable, and a strong baseline.

**Task.** Implement:

- `ols_fit(X, y)`: returns the weight vector `w` with the **intercept first**, so `w[0]` is the intercept and `w[1:]` matches the columns of `X`. Use `np.linalg.lstsq` (do not invert `X.T @ X` yourself).
- `predict_linear(w, X)`: returns `w[0] + X @ w[1:]`.
- `r2_score(y, pred)`: `1 - SS_res / SS_tot`. If `y` is constant, return `1.0` when the prediction is exact, otherwise `0.0`.

**What if** you report only R2? A line fitted through curved data can still score above 0.9 while being wrong at both ends. Always look at residuals too (lesson 1).
