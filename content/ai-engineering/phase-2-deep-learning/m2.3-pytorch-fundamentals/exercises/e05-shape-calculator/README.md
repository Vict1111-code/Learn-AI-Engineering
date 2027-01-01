# E05. A shape calculator you can trust
**Scenario.** Before a code review, a senior engineer at a health-tech start-up in Accra writes the shape of every tensor next to each line. You want a tool that does the same thing for you, so that a test can say "this line gives `(32, 32)`, not `(32,)`" before the model ever trains. PyTorch follows the same broadcasting and matrix rules as NumPy, so you write the calculator with NumPy's rules and plain tuples, and check it against NumPy itself.

**Task.** Shapes are tuples of non-negative integers. Do not create any arrays in your functions; only reason about the tuples.

- `broadcast_shape(a, b)`: the shape of `x + y` for arrays with shapes `a` and `b`. Line the shapes up from the **right**. Two sizes fit if they are equal or one of them is 1; the result takes the larger one (and 0 if the other is 1 and this one is 0). A missing size counts as 1. Raise `ValueError` when two sizes do not fit.
- `reshape_shape(shape, new)`: the shape of `x.reshape(new)`. At most one entry of `new` may be `-1`; it becomes whatever makes the number of elements equal. Raise `ValueError` for more than one `-1`, or when the sizes cannot match.
- `matmul_shape(a, b)`: the shape of `x @ y` for shapes with at least 2 dimensions each. The last two sizes follow the matrix rule `(n, k) @ (k, m) -> (n, m)`, and `ValueError` if the two `k` differ. All sizes before them are batch sizes, combined with `broadcast_shape`.
- `is_silent_broadcast(a, b)`: `True` when `a` and `b` are different shapes of the **same number of elements** and yet broadcast to a shape with more elements. This is the `(32, 1) - (32,)` trap of lesson 1.

**Why this is a piece of the project.** Your training template checks the shape of the model's output against the labels before the first step. This calculator is how you write that check, and how you write tests that fail for the right reason.

**What if** a shape contains a 0, as an empty batch does? `(0, 3) + (1, 3)` is a perfectly legal `(0, 3)`. Code that divides by the batch size should refuse empty batches somewhere, but broadcasting will not do it for you.
