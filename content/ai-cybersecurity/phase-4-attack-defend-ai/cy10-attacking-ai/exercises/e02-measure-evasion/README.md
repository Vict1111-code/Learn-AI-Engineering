# E02. Measure evasion

**Scenario.** The red team reports how fragile a model is as a number: the attack success rate, the fraction of correct inputs that can be flipped within a small budget (lesson 2).

**Task.** Using NumPy, write `attack_success_rate(weights, threshold, X, budget)`.

- The model scores a row `x` as `weights @ x` and labels it `1` when the score is above `threshold`. Assume every row of `X` is currently labelled `1` (score above threshold).
- The smallest single-feature change that flips a row is `(score - threshold) / max(abs(weights))` (Module cy08).
- Return the fraction of rows whose flip distance is `<= budget`, as a float.

**Hints.** `scores = X @ weights`. `flip = (scores - threshold) / np.max(np.abs(weights))`. The rate is `float(np.mean(flip <= budget))`.

**What if** you forgot to divide by the strongest weight and used the raw gap as the distance? A model with large weights would look robust (big gaps) when in fact a tiny nudge flips it. The division is what turns a score gap into a real change.

**This is a piece of the project.** This is your evasion finding, one number per budget.
