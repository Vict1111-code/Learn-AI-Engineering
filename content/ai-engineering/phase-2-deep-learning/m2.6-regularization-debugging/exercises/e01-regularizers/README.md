# E01. Four ways to stop memorizing
**Scenario.** Your network knows the 200 training photos by heart and fails on new ones. You will write the four standard brakes yourself, because each of them has one detail that people get wrong.

**Task.**

- `dropout(x, p, training, rng)`: in training, set each number to 0 with probability `p` and divide the others by `1 - p`, so that the average stays the same. Otherwise return `x` unchanged. Draw with `rng.random(x.shape) >= p` for the numbers to keep. Raise `ValueError` unless `0 <= p < 1`.
- `decay_groups(shapes)`: `shapes` is a dict from parameter name to shape. Return `(decay, no_decay)`, two sorted lists of names. Weight decay is used only for parameters with two or more dimensions. Biases and normalization scales have one.
- `smooth_labels(y, k, eps)`: a `(n, k)` array: the right class gets `1 - eps + eps / k`, every other class `eps / k`. The model is then never asked to be 100% sure.
- Class `EarlyStopper(patience, min_delta=0.0)` with a method `update(val_loss)` that returns `True` when training should stop. A loss counts as better only if it is lower than the best one so far by **more than** `min_delta`. Stop after `patience` updates in a row without a better loss. Keep `best` (the loss) and `best_step` (counted from 0). A loss of `nan` counts as not better.

**What if** you forgot to divide by `1 - p`? In training half of the signal is missing, in prediction all of it is there. Every layer would receive twice what it is used to, and only in production.
