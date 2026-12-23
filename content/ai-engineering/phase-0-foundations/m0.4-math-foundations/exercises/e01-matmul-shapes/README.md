# E01. Will these matrices multiply?
**Scenario.** A delivery app scores 1,000 orders using 5 features each, with 3 output scores (cost, time, risk). Before you write any model code you must know the shapes.

**Task.** In `solution.py`:
1. `matmul_shape(a_shape, b_shape)` returns the shape of `A @ B` for 2-D shapes, or raises `ValueError` if they are incompatible.
2. `linear_layer(X, W, b)` returns `X @ W + b` for `X` `(n, d)`, `W` `(d, k)`, `b` `(k,)`. Raise `ValueError` with a clear message if shapes do not fit.

**What if** you swapped `X` and `W`? You get a shape error at best; at worst, when `n == d`, a wrong answer.
