# E08. A three-class network, trained by your own hands
**Scenario.** A cassava processor in Ogun sorts tubers into three grades (A, B, reject) from two measurements taken on the conveyor: weight and a colour score. Logistic regression handles two classes; here there are three, and the borders between them are not straight. You will build the whole thing in NumPy: a ReLU hidden layer, a softmax output, the cross-entropy loss, its gradients and the training loop. It is the same network that PyTorch would build, with nothing hidden.

**Task.** `X` is `(n, d)`, `y` holds class numbers `0 .. k-1`. The parameters are a dict `p` with `W1 (d, h)`, `b1 (h,)`, `W2 (h, k)`, `b2 (k,)`.

- `init_params(d, h, k, seed=0)`: with `rng = np.random.default_rng(seed)`, draw `W1 = rng.normal(0, sqrt(2 / d), (d, h))` and then `W2 = rng.normal(0, 0.1 * sqrt(1 / h), (h, k))`, in that order. Biases are zeros. The last layer starts ten times smaller on purpose, so that the untrained network is unsure and its first loss is close to `log(k)` (example 2 of this module).
- `loss_and_grads(p, X, y)`: forward `H = relu(X @ W1 + b1)`, logits `Z = H @ W2 + b2`, loss = mean cross-entropy, computed stably (subtract each row's maximum before `exp`). Return `(loss, grads)` with the same keys and shapes as `p`. Backward: `dZ = (softmax(Z) - one_hot(y)) / n`; the ReLU passes the gradient only where its input was `> 0`. No loops over rows.
- `train(p, X, y, lr, steps)`: plain gradient descent. Return `(new_p, losses)`, with the loss measured **before** each step. Do not change the arrays of the `p` you were given.
- `predict(p, X)`: the class with the largest logit for each row, as an integer array.

**Why this is a piece of the project.** The project trains a network on two moons with your engine. This vectorised version is the fast twin you compare against: same data, same starting weights, the two loss curves must agree.

**What if** you forgot to divide `dZ` by `n`? The gradients would be `n` times too large, so the "right" learning rate would depend on the batch size. Doubling the batch would suddenly make training diverge. Averaging in the loss and in the gradient keeps the learning rate meaningful.
