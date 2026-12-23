# E02. Check a derivative with numbers
**Scenario.** Before trusting a hand-derived gradient, engineers compare it with a numerical estimate. Bugs in backpropagation are caught this way.

**Task.** Implement `numeric_grad(f, x, eps=1e-5)` for scalar function `f` of a 1-D array `x`, using the central difference `(f(x+h) - f(x-h)) / (2*eps)` per coordinate. Then `grad_check(f, grad_f, x, tol=1e-6)` returns `True` when the largest absolute difference between `grad_f(x)` and the numeric gradient is below `tol`.

Do not change `x` permanently.

**What if** you used the one-sided difference? It is less accurate, and a correct gradient might fail a tight tolerance.
