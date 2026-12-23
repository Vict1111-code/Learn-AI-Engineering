# E02. A dataset of your own
**Scenario.** Water pumps send vibration readings. Each recording has a different length, and the label says whether the pump failed within a week. PyTorch has no ready-made class for this, and real projects almost never fit a ready-made class.

**Task.**

- Class `PumpDataset(recordings, labels, mean=None, std=None)`, a subclass of `torch.utils.data.Dataset`.
  - `recordings` is a list of lists of numbers, `labels` a list of 0 and 1. Raise `ValueError` if the lengths differ.
  - If `mean` and `std` are not given, compute them over **all readings of all recordings together** and keep them as the floats `self.mean` and `self.std` (dividing by the number of readings). If they are given, use them. That is how the validation data reuses the numbers of the training data.
  - `len(ds)` is the number of recordings. `ds[i]` returns `(x, y)`: `x` is the normalized recording as a `float32` tensor, `y` is the label as an `int64` tensor without dimensions.
- `pad_batch(items)`: a **collate function**. It receives a list of `(x, y)` and returns `(X, mask, y)`: `X` `(B, T)` filled with zeros after the end of each recording, `mask` `(B, T)` of type `bool`, `True` for real readings, and `y` `(B,)`.
- `make_loader(ds, batch_size, shuffle, seed=0)`: a `DataLoader` that uses `pad_batch`. Two loaders with the same seed must give the same order.

**What if** the validation set computed its own mean? A pump that vibrates twice as strongly as normal would be scaled back to look normal. The model would lose exactly the signal it needs.
