# E07. What does "no groups at all" score?

**Scenario.** An analyst at a supermarket chain in Kano says: "Silhouette 0.39 at `k = 4`, so we have four customer types." Lesson two taught you the reply: uniform noise with no groups also gives silhouettes around 0.37 to 0.39, and it also has a "best k". Before you believe any score, you need the same score on **data of the same size and ranges that has no structure**. You will build that baseline, and the small rule that compares against it.

**Task.** NumPy only.

- `standardise(X)`: return `(Z, mean, std)` with `Z = (X - mean) / std` per column (population standard deviation, NumPy's default). A column with zero spread gets `std` `1.0`.
- `uniform_like(X, seed)`: an array of the same shape as `X`, where each column is drawn uniformly between that column's minimum and maximum in `X`. Use one call: `np.random.default_rng(seed).uniform(low, high, size=X.shape)`, with `low` and `high` the column minimums and maximums.
- `baseline_scores(X, k, score_fn, repeats=5, seed=0)`: for `r` in `0 .. repeats - 1`, make `uniform_like(X, seed + r)` and call `score_fn(noise, k)`. Return the scores as a list of Python floats. Raise `ValueError` if `repeats < 1`.
- `verdict(real_score, baseline, margin=0.05)`: `"structure"` if `real_score` is greater than the **best** baseline score plus `margin`, otherwise `"no better than noise"`. Raise `ValueError` for an empty baseline.

**Why this is a piece of the project.** Part B, step 3 of the Customer Segments Audit asks for the same table "on a structureless dataset (uniform noise of the same size and ranges)", and the tests of the project check exactly that. `score_fn` is where your silhouette from E02 or your stability from E06 goes.

**What if** you draw the noise between 0 and 1 instead of each column's own range? Then the baseline has different scales from your data, and after scaling it is a different problem. Same size and same ranges, or the comparison is unfair.

**What if** the real data only beats the noise by 0.01? That is within what another seed would change. The margin is there so that you do not announce four customer types on a rounding error.
