# E05. Three neurons, then a whole layer

**Scenario.** A savings group in Abeokuta wants a first warning when a member may miss the next contribution. Two numbers describe each member: weeks since the last payment, and the share of the last ten meetings they missed (both already scaled to small numbers). A tiny network of three neurons turns them into a risk between 0 and 1. The weights are given; you compute what the network says, first one member at a time, then for the whole group in one matrix product.

**Task.** In `solution.py` write three functions, NumPy only.

1. `sigmoid(z)` returns `1 / (1 + e^(-z))` for a number or an array. It must not overflow for large negative `z` (try `-1000`): use `np.exp` of a non-positive number only, for example with `np.where`.
2. `neuron(x, w, b) -> float`: one neuron. `x` and `w` are 1-D arrays of the same length, `b` a number. Return `sigmoid(x @ w + b)` as a Python float. Different lengths raise `ValueError`.
3. `forward(X, W1, b1, W2, b2) -> np.ndarray`: the whole network for many members. `X` has shape `(n, d)`, `W1` `(d, h)`, `b1` `(h,)`, `W2` `(h, k)`, `b2` `(k,)`. The hidden layer is `H = sigmoid(X @ W1 + b1)`, the output is `sigmoid(H @ W2 + b2)`, shape `(n, k)`. Any shape that does not fit raises `ValueError` with a message that names both shapes.

**Why this is a piece of the project.** The project's model is one "neuron" without the sigmoid: `cost = w * distance + b`. Here you see that a network is the same weighted sum, done many times and squeezed. Phase 2 trains exactly this.

**What if** you wrote `1 / (1 + np.exp(-z))` directly? For `z = -1000`, `np.exp(1000)` overflows to `inf`. The answer `0.0` still comes out, but with a warning, and the same habit breaks the log loss of exercise 7. Stable formulas are a habit, not a trick.

**What if** you swap `W1` and `W2`? With these shapes the product fails at once, and that is good. With square weight matrices it would run and give a wrong answer, which is why you check shapes before anything else.

*Adapted from the 01 Edu subject [Neural networks, exercises 1 and 2](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/neural-networks), rewritten for this course.*
