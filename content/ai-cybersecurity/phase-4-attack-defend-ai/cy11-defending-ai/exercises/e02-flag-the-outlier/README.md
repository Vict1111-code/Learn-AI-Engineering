# E02. Flag the outlier

**Scenario.** An evasion attempt often pushes a feature outside the range real data occupies (lesson 2). An out-of-distribution detector flags inputs that fall outside the normal band so the app can refuse them or send them to a human.

**Task.** Using NumPy, write `ood_flags(values, low, high)`.

- `values` is a 1-D array of a feature's values.
- Return a NumPy boolean array, `True` where a value is **below `low` or above `high`** (outside the normal band), `False` otherwise.

**Hints.** `(values < low) | (values > high)`. Use `|`, not `or`, on arrays.

**What if** you flagged only values above `high`? An attacker who pushes a feature far **below** the normal range sails through. Both ends of the band matter.

**This is a piece of the project.** This detector is your evasion catch, paired with the hardened model.
