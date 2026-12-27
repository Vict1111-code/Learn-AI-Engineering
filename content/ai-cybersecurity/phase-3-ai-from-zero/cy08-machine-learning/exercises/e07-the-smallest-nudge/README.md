# E07. The smallest nudge

**Scenario.** A model's answer can be pushed. You measure how easily by finding the smallest single-feature change that flips a linear classifier's prediction (lesson 5). This is a defensive measurement: a model flipped by a tiny nudge is brittle.

**Task.** Using NumPy, write `smallest_nudge(weights, threshold, x)`.

- The model predicts class `1` when `weights @ x > threshold`, else class `0`.
- `x` is currently predicted `1` (you may assume its score is above the threshold).
- Return the smallest **absolute** change applied to a **single** feature that would bring the score to the threshold (and so flip the prediction toward `0`).
- Moving feature `i` by `d` changes the score by `weights[i] * d`. To cancel the gap `score - threshold`, the cheapest feature is the one with the **largest absolute weight**. The answer is `(score - threshold) / max(abs(weights))`.
- If all weights are zero, return `float("inf")` (nothing you move changes the score).

**Hints.** Compute the score, the gap to the threshold, and divide by the largest absolute weight. `np.max(np.abs(weights))` gives that; guard the all-zero case.

**What if** you always used the first feature instead of the most influential one? You would report a larger nudge than an attacker actually needs, and call a brittle model safe. The attacker spends their budget on the strongest weight.

**This is a piece of the project.** You report how small a nudge flips your model, as a measure of its robustness.
