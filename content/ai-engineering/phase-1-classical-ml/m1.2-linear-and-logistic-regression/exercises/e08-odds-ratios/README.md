# E08. Weights a loan officer can read
**Scenario.** The lender's logistic model is fitted, and the weights are in original units (exercise E07 showed how). A loan officer asks: "What does one more late payment do to an applicant's chance of default? And 50,000 naira more income?" The honest answer is about odds, and it depends on where the applicant starts. You will write the helpers that turn weights into sentences an officer can check.

**Task.** Implement, with the standard library `math` (NumPy is allowed too):

- `odds(p)`: `p / (1 - p)`. Raise `ValueError` unless `0 <= p < 1`.
- `prob_from_log_odds(z)`: `1 / (1 + e^-z)`, as a float, without overflow for `z = +-1000`.
- `odds_ratio_table(names, w, steps)`: `w` is the weight vector with the intercept first, `names[i]` is the name of weight `w[i + 1]`, and `steps[i]` the size of a "typical change" of that column (1 late payment, 50,000 naira). Return a list of `(name, odds_ratio)` with `odds_ratio = exp(w[i + 1] * steps[i])`, as floats, sorted so that the ratio **furthest from 1** comes first (compare `abs(log(ratio))`; ties keep the input order).
- `new_probability(p, coef, delta)`: the probability after the column rises by `delta`: add `coef * delta` to the log-odds of `p` and convert back.

**Why this is a piece of the project.** The report asks for "coefficients as odds ratios with plain-language meaning". This table, with the step size written next to each row, is that section, and `new_probability` gives the worked example for one applicant.

**What if** the officer hears "odds ratio 2.0" and says "twice the risk"? For an applicant at 10% it means about 18%; for an applicant at 60% it means 75%. Always show one or two `new_probability` cases next to the table, so nobody reads an odds ratio as a risk ratio.
