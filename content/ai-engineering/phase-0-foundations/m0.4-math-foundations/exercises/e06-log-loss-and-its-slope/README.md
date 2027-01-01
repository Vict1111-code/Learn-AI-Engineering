# E06. How wrong is a probability?

**Scenario.** A loan app in Nairobi predicts, for each applicant, the probability of repaying on time. Later it learns what really happened (1 repaid, 0 did not). To compare two models it needs one number that punishes a confident wrong answer much more than a hesitant one. That number is the **log loss**, and it is the negative log-likelihood of lesson 3: the smaller it is, the more probable the model made what really happened.

**Task.** In `solution.py` write three functions, NumPy only.

1. `log_loss(y_true, p, eps=1e-15) -> float`: the mean of `-(y log p + (1 - y) log(1 - p))`. Clip `p` to `[eps, 1 - eps]` first, so that a prediction of exactly 0 or 1 gives a large number and not `inf`. `y_true` must contain only 0 and 1, `p` only values in `[0, 1]`, and both the same shape; otherwise raise `ValueError`.
2. `log_loss_from_logits(y_true, z) -> float`: the same loss when the model gives a score `z` and `p = sigmoid(z)`. Compute it without forming `p`, as the mean of `logaddexp(0, z) - y * z`, so that huge scores do not overflow.
3. `logit_gradient(y_true, z) -> np.ndarray`: the gradient of `log_loss_from_logits` with respect to each `z`. By the chain rule it is `(sigmoid(z) - y) / n`. Return an array of the same shape as `z`.

**Why this is a piece of the project.** Not the project's loss: that one is the squared error of a price. But the project asks you to check an analytic gradient against a numerical one, and the tests here do exactly that for a second loss. If `(sigmoid(z) - y) / n` passes, you have used the chain rule correctly.

**What if** you do not clip? One applicant with `p = 0.0` who then repays makes the loss `inf`, and the mean over a million applicants is `inf` too. One line of the file would hide everything else.

**What if** a model predicts 0.5 for everybody? Its loss is `log 2`, about `0.693`. Any useful model must beat that number, so keep it in your head as the "knows nothing" line.

*Adapted from the 01 Edu subject [Neural networks, exercise 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/neural-networks), rewritten for this course.*
