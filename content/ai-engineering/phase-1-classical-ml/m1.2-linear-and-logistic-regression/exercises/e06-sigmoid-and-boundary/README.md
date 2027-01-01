# E06. Where the model changes its mind
**Scenario.** A tutoring centre in Makurdi fitted a logistic model: the chance that a student passes the mock exam from the hours they studied last week. The centre wants three things it can put on a poster: the chance for any number of hours, the pass or fail call, and "the number of hours where the model changes its mind". Later the model gets a second input (past attendance), and the poster needs the line that separates the two calls.

**Task.** Implement, with NumPy:

- `predict_probability(coefs, x)`: `coefs = [coef, intercept]` and `x` a 1-D array; return `1 / (1 + exp(-(coef * x + intercept)))`. It must not overflow or warn for scores of `+-1000`.
- `predict_class(coefs, x, threshold=0.5)`: an integer array, `1` where the probability is at least `threshold`.
- `boundary_1d(coefs, threshold=0.5)`: the value of `x` where the probability equals `threshold`, as a float: solve `coef * x + intercept = log(t / (1 - t))`. Raise `ValueError` when `coef` is 0 or `threshold` is not strictly between 0 and 1.
- `boundary_x2(w, x1, threshold=0.5)`: for a model with two inputs and `w = [w0, w1, w2]` (intercept first), the value of `x2` on the boundary line for each value in `x1`: solve `w0 + w1 * x1 + w2 * x2 = log(t / (1 - t))`. Return an array. Raise `ValueError` when `w2` is 0.

**Why this is a piece of the project.** Your loan scorer turns probabilities into decisions. The boundary is what you show a loan officer: "below this income, with this many late payments, the model says decline". Moving the threshold moves the line.

**What if** the threshold falls from 0.5 to 0.2? `log(0.2 / 0.8)` is negative, so the boundary moves to fewer hours: more students are flagged as likely to pass. The same model, a different decision.

*Adapted from the 01 Edu subject [classification-with-scikit-learn, exercises 2 and 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/classification-with-scikit-learn), rewritten for this course.*
