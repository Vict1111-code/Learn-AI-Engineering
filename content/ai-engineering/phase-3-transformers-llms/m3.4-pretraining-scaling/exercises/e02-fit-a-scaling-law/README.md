# E02. Fit a scaling law
**Scenario.** Before a company trains a large model, it trains a row of small ones and draws a curve through their results. The curve says what the large one will reach, and if it is worth the money. A wrong curve costs millions. You fit curves to five real runs and find out how far you can trust them.

Only NumPy is needed.

**The five runs.** I trained five models like the GPT of Module 3.3 on WikiText-2, all with the same 1,228,800 tokens (600 steps of 16 windows of 128 tokens), and measured the validation loss. They are in `RUNS`, given in the starter.

**Task.**

- `fit_offset_law(n, loss)`: fit `loss ≈ E + A · n^(-alpha)` and return `(E, A, alpha)`. Method: try 2,000 or more values for `E`, evenly from 0 to just below the smallest loss. For each one, `log(loss - E)` against `log(n)` is a straight line: fit it with `np.polyfit`. Keep the `E` with the smallest sum of squared errors **in the loss itself**.
- `fit_pure_law(n, loss)`: the same without an offset, `loss ≈ A · n^(-alpha)`. Return `(A, alpha)`.
- `predict(params, n)`: works with both, with 3 values or with 2.
- `leave_last_out(n, loss, fit)`: fit with all runs except the largest, and return the predicted minus the real loss of the largest. `fit` is one of your two functions. This is the honest test of a curve: does it predict a run that it has not seen?
- `chinchilla_loss(n, tokens, c)`: `c` is a dictionary with `E, A, B, alpha, beta`. Returns `E + A / n^alpha + B / tokens^beta`.
- `best_split(flops, c)`: of all `n` with `tokens = flops / (6 n)`, the one with the smallest `chinchilla_loss`. Search at least 10,000 values of `n`, evenly spaced on a log scale between 10⁶ and 10¹⁴. Return `(n, tokens)`.

Two sets of constants are given: those published with the Chinchilla paper, and those of a later replication from the same data.

**What if** you only trusted the pure law, a straight line in log-log? Look at your result for `leave_last_out`, and at the value of `E`. With a fixed amount of data, the loss cannot fall forever, however large the model.
