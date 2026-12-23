# E03. Backpropagation by hand, once in your life
**Scenario.** A teammate's network trains, but badly. The loss goes down slowly and stops too early. There is no error message, because a wrong gradient is still a number. The only way to know is to understand the backward pass and to check it.

**Task.** The network has one hidden layer: `Z1 = X @ W1 + b1`, `H = tanh(Z1)`, `z = (H @ W2 + b2)`, and the loss is the mean binary cross-entropy on the logits `z`. Shapes: `X (n, d)`, `W1 (d, h)`, `b1 (h,)`, `W2 (h, 1)`, `b2 (1,)`, `y (n,)`. The parameters come as a dict `p` with those four names.

- `loss_and_grads(p, X, y)`: return `(loss, grads)`, where `grads` has the same keys and shapes as `p`. No loops.
- `numeric_grads(f, p, h=1e-5)`: central differences for every number in every array of `p`, where `f(p)` returns a loss. Leave `p` exactly as you found it.
- `max_relative_error(a, b)`: over all keys, the largest `|a - b| / max(|a| + |b|, 1e-8)`.
- `train(p, X, y, lr, steps)`: plain gradient descent. Return `(new_p, losses)`, with the loss measured *before* each step. Do not change the `p` that was passed in.

**The backward pass in words.** Start with the error `(sigmoid(z) - y) / n`, as a column. For `W2`, multiply it by what came in, `H`. To pass it back to the hidden layer, multiply by `W2` and then by the slope of tanh, `1 - H**2`. For `W1`, multiply that by what came in, `X`. Biases receive the sum over the rows.

**What if** you forgot the `1 - H**2`? The network would still learn something, just worse. That is exactly the bug in the scenario, and the numeric check finds it in a second.
