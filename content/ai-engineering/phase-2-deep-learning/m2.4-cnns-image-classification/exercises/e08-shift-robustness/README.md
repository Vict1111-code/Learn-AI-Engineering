# E08. Does it still work when the camera moves?
**Scenario.** Example 1 of this module showed a model that fell from 0.92 to 0.13 when digits moved away from the centre. The returns desk is about to move its camera to a new counter, and the manager asks: "How far can it move before the classifier breaks?" You write a test that moves every test image by a few pixels in each direction, asks the model again, and reports the accuracy for every shift, the worst one and the drop. It works with any model, because it only needs a `predict` function.

**Task.** `X` is `(N, H, W)`, `y` holds the true classes, `predict(X)` returns one class per image.

- `shift(X, dy, dx)`: every image moved `dy` rows down and `dx` columns right (negative values move up and left). Pixels that leave the image are lost, and zeros come in. A shift as large as the image gives all zeros. Do not change `X`, and do not use `np.roll`, which wraps pixels around to the other side.
- `robustness(predict, X, y, shifts)`: a dict `{(dy, dx): accuracy}` for each shift in the list, with the accuracy as a `float`.
- `accuracy_drop(report)`: the accuracy at `(0, 0)` minus the lowest accuracy in the report. Raise `ValueError` if `(0, 0)` is missing: without the unshifted score there is nothing to compare with.
- `worst_shift(report)`: the `(shift, accuracy)` pair with the lowest accuracy. For equal accuracies choose the smaller shift (by `abs(dy) + abs(dx)`), and then the one that comes first in the report.

**Why this is a piece of the project.** The project's failures report ends with what the desk should check by hand. "Accuracy falls from 0.91 to 0.74 when an item lies 3 pixels off centre" is a sentence the manager can act on: mark the spot on the counter.

**What if** you used `np.roll` to move the images? A shirt pushed off the right edge would reappear on the left. The test images would contain things no camera ever sees, and the robustness numbers would be about the wrapping, not about the move.
