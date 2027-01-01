# E06. Score a network from its probabilities
**Scenario.** An agritech start-up in Ibadan bought a small "will this farmer repay the input loan?" network from a vendor. The vendor sends only the weights, and a spreadsheet with its probabilities for last season's farmers. Before anyone trusts it, you run the network yourself on the same rows, check that your probabilities match, and score it with the log loss. You also compute the score of the laziest possible model, one that gives every farmer the same chance, because a network that cannot beat that is worth nothing.

**Task.** Write, with NumPy:

- `forward(X, W1, b1, w2, b2)`: `X` is `(rows, features)`, `W1` is `(features, hidden)`, `b1` is `(hidden,)`, `w2` is `(hidden,)` and `b2` is a number. Hidden layer: sigmoid of `X @ W1 + b1`. Output: sigmoid of `H @ w2 + b2`. Return a 1-D array of probabilities.
- `log_loss(y, p, eps=1e-15)`: first clip every `p` into `[eps, 1 - eps]`, then return the mean of `-(y * log(p) + (1 - y) * log(1 - p))` as a `float`. Raise `ValueError` if `y` and `p` have different lengths, if they are empty, or if `y` holds anything other than 0 and 1.
- `constant_log_loss(y)`: the log loss of predicting the share of ones in `y` for every row. If that share is 0 or 1, the answer is (almost) 0.
- `beats_constant(y, p, margin=0.0)`: `True` when `log_loss(y, p)` is lower than `constant_log_loss(y) - margin`.

**Why this is a piece of the project.** In the project you report a loss after training. A loss alone means little. "0.29 against 0.69 for a constant guess" is a result that a manager can understand.

**What if** the vendor's spreadsheet contains a probability of exactly 0 for a farmer who did repay? Without the clip, `log(0)` is minus infinity and the whole average becomes infinite. With the clip it becomes about 34.5 for that row: a very large penalty, but a number. That single row will still dominate the mean, which is what it should do: the model was certain and wrong. (Exercise E02 shows the even better way, when you have the logits and not only the probabilities.)

*Adapted from the 01 Edu subject [neural-networks, exercises 3 and 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/neural-networks), rewritten for this course.*
