# E01. Three optimizers, same gradients
**Scenario.** Your team copied an optimizer from a blog post. It trains, but worse than the same model in PyTorch, and nobody knows why. You will write the optimizers yourself and compare every step with PyTorch.

**Task.** Parameters and gradients are dicts of NumPy arrays with the same keys. Each optimizer is a class whose `step(params, grads)` changes the arrays in `params` **in place** and returns nothing. It must not change `grads`.

- `SGD(lr, momentum=0.0)`: for each key, `v = momentum * v + g`, then `p -= lr * v`. `v` starts at zero.
- `Adam(lr, betas=(0.9, 0.999), eps=1e-8)`: keep a step counter `t` that starts at 1 on the first step.
  - `m = b1*m + (1-b1)*g` and `s = b2*s + (1-b2)*g**2`, both starting at zero
  - correct the start: `m_hat = m / (1 - b1**t)` and `s_hat = s / (1 - b2**t)`
  - `p -= lr * m_hat / (sqrt(s_hat) + eps)`
- `AdamW(lr, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.01)`: first shrink the weights, `p -= lr * weight_decay * p`, then do the Adam step. The decay is never mixed into `g`.

**What if** you left out the two corrections in Adam? On the first step `m` holds only a tenth of the gradient and `sqrt(s)` only about a thirtieth. The first step would be about three times too large, exactly when the network is most fragile.
