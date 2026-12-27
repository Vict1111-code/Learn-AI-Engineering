# E05. Catch the poison

**Scenario.** Poisoned points usually sit far from the honest points of their class (lesson 5). An integrity check flags examples whose distance from a **trusted** reference centre exceeds a threshold. The reference must be trusted, not the batch itself, because the poison moves the batch's own centre.

**Task.** Using NumPy, write `poison_flags(batch, reference_centre, threshold)`.

- `batch` is an array of shape `(n, d)`.
- `reference_centre` is a length-`d` trusted centre.
- Return a NumPy boolean array, `True` where a row's Euclidean distance from `reference_centre` exceeds `threshold`.

**Hints.** `np.linalg.norm(batch - reference_centre, axis=1) > threshold`.

**What if** you measured distance from the batch's own mean instead of the trusted centre? The planted points drag that mean toward themselves, so they look less like outliers and the check misses them. The reference has to be trusted.

**This is a piece of the project.** This check is your data-integrity defence, reported with precision and recall.
