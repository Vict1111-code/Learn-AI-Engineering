# E04. BatchNorm, LayerNorm and the bug that appears in production
**Scenario.** A model scores 94% in the notebook. In production, where requests arrive one at a time, it scores 71%. The weights are the same. The normalization layer is not: someone forgot to switch it from training to prediction.

**Task.** `X` has shape `(rows, features)`.

- `layer_norm(X, gamma, beta, eps=1e-5)`: for each **row**, subtract its mean, divide by `sqrt(variance + eps)`, then multiply by `gamma` and add `beta` (both of shape `(features,)`). Variance divides by the number of values, not by one less.
- Class `BatchNorm(features, momentum=0.1, eps=1e-5)` with arrays `gamma` (ones), `beta` (zeros), `running_mean` (zeros), `running_var` (ones), and a method `forward(X, training)`:
  - in training: use the mean and variance of each **column** in this batch. Then update the memory: `running = (1 - momentum) * running + momentum * batch_value`. For the *running* variance only, use the version that divides by `rows - 1`, as PyTorch does.
  - in prediction: use `running_mean` and `running_var`, and change nothing.
  - training with a single row must raise `ValueError`.
- `init_std(n_in, activation)`: the starting standard deviation of the weights: `sqrt(2 / n_in)` for `"relu"`, `sqrt(1 / n_in)` for `"tanh"` and `"linear"`. Anything else raises `ValueError`.

The tests compare with numbers from PyTorch 2.16.

**What if** the model stays in training mode for a batch of one? Every feature minus its own mean is zero. The model would give every customer the same answer. PyTorch refuses this case, and so should you.
