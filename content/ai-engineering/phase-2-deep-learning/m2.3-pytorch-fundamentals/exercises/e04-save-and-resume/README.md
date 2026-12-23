# E04. Save, crash, continue
**Scenario.** You train on a rented GPU that can be taken away at any moment, because that is much cheaper. It happens at 3 a.m. A good checkpoint means you lose ten minutes. A careless one means you lose the night, or worse, you continue with a slightly different training run and never notice.

**Task.**

- `save_checkpoint(path, model, optimizer, epoch)`: one file with the model weights, the optimizer state, the epoch and PyTorch's random state (`torch.get_rng_state()`). Write to a temporary file in the same folder first and then use `os.replace`, so that a crash while saving can never destroy the previous checkpoint.
- `load_checkpoint(path, model, optimizer=None)`: put everything back and return the epoch. Load with `weights_only=True` and `map_location="cpu"`. If `optimizer` is `None`, restore only the weights, and leave the random state alone.
- `freeze(model, prefix)`: switch off gradients for every parameter whose name starts with `prefix`. Return how many **numbers** (not tensors) are still trainable. Raise `ValueError` if no name matches, because a typing mistake here would silently train everything.

The main test trains for four epochs in one go, and again as two epochs, save, load into a **new** model, two more epochs. The results must be identical to the last bit.

**What if** you saved only the weights? Adam would forget its averages, the dropout pattern would change, and the loss would jump after every restart. The run would still finish, which is why people do not notice.
