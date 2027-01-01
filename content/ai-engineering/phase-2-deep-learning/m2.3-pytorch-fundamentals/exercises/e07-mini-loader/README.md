# E07. A loader of your own: epochs and batches
**Scenario.** A weather start-up in Abuja trains a rainfall model on a small edge computer at each station, where installing PyTorch is not possible. Someone must still feed the model random batches, epoch after epoch, in a way that can be repeated exactly. You write the part of a DataLoader that matters for learning: shuffling, batching and counting steps.

**Task.** Write, with NumPy:

- `steps_per_epoch(n_rows, batch_size, drop_last=False)`: how many batches one epoch has. With `drop_last=True` an incomplete last batch is not counted.
- `total_steps(n_rows, batch_size, epochs, drop_last=False)`: the number of optimizer steps for the whole run.
- Class `Loader(X, y, batch_size, shuffle=False, seed=0, drop_last=False)`:
  - Raise `ValueError` if `X` and `y` have different numbers of rows, or if `batch_size < 1`.
  - `len(loader)` is `steps_per_epoch(...)`.
  - Iterating over the loader runs **one epoch** and yields `(X_batch, y_batch)` pairs. Without shuffling, rows come in their original order. With shuffling, each epoch uses a new order from `rng.permutation(n)`, where `rng = np.random.default_rng(seed)` is created **once**, in the constructor. Every row appears exactly once per epoch (except the dropped tail when `drop_last=True`).
  - Do not change `X` or `y`.

**Why this is a piece of the project.** Your template logs the step number, and the learning-rate schedule from module 2.2 needs the total number of steps before training starts. Both come from these two counting functions, and repeatable orders come from seeding once.

**What if** you wrote `np.random.default_rng(seed)` inside the loop over epochs? Every epoch would get the same order. The model would see the same batches in the same sequence forever, and any effect of the order would be baked in. Two loaders with the same seed should agree with each other, not each epoch with the one before.

*Adapted from the 01 Edu subject [keras, exercise 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/keras) (epochs and batch size), rewritten for this course.*
