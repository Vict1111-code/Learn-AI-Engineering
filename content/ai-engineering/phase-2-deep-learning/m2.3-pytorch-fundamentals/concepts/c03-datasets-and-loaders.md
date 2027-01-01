---
id: c03
title: "Dataset and DataLoader: feeding the model"
minutes: 60
---

## In plain words

A restaurant kitchen has a store room and a waiter. The store room knows how many dishes are possible and can fetch any one of them by number. The waiter decides the order, carries several plates at once, and keeps the tables busy. A Dataset is the store room and a DataLoader is the waiter. If the waiter always serves in the same order, the same tables always wait longest, and a model trained that way learns the order instead of the food. The one thing to remember: look at one batch with your own eyes before you train on thousands.

## Concept

Training needs a steady supply of random batches. PyTorch splits this job in two. A **Dataset** answers two questions: how many examples are there, and what is example number `i`? A **DataLoader** does the rest: it shuffles, collects examples into batches, and can prepare them in the background. You write the first, usually in twenty lines, and configure the second. Many "model problems" are really data-feeding problems, so this is worth learning well.

## Deep dive

**The Dataset contract.** `__len__` returns the number of examples, and `__getitem__(i)` returns one example, usually `(x, y)` as tensors. It should return the *same* example for the same `i`, unless you use random augmentation on purpose. Load small data into memory in `__init__`. For large data, keep only the file names there and open one file in `__getitem__`.

**Fit on the training data only.** Means, vocabularies and category lists are learned from the training part and passed to the validation dataset. This is the leakage rule of Module 1.6 in a new place.

**Collating.** The loader receives a list of examples and must stack them. This works when all shapes are equal. For texts or recordings of different lengths you write a `collate_fn` that pads them to the longest one *in the batch* and also returns a **mask** that marks the real values. Never guess padding from the value 0. Zero can be a real measurement.

**Shuffle the training data, not the validation data.** Files are often sorted by class or by date. Without shuffling, the model sees one class for a while and then only the other, and it swings between them. For validation, the order does not change the result, and a fixed order makes errors easy to trace.

**The last batch.** 1,000 examples in batches of 64 leave a last batch of 40. Keep it for validation, and weight the averages by batch size. For training with BatchNorm you may set `drop_last=True`, because a last batch with one row would fail.

**Speed.** `num_workers=4` prepares batches in four extra processes, so the GPU does not wait. `pin_memory=True` speeds up the copy to a GPU. Measure before you tune: run through the loader once *without* the model. If that alone takes most of the time of an epoch, the data is your bottleneck. For small data in memory, `num_workers=0` is often the fastest.

**On Windows and Mac,** worker processes start by importing your script again. Put the training code under `if __name__ == "__main__":`, or it will start itself repeatedly.

**Repeatable order.** Give the loader its own `generator=torch.Generator().manual_seed(0)`. Random augmentation with NumPy inside workers needs its own seeds. In older setups, all workers produced the same "random" numbers.

**Unbalanced classes.** A `WeightedRandomSampler` shows rare examples more often. Remember from Module 1.4 that this changes the probabilities the model outputs.

**Look at a batch.** Before the first training run, take one batch, print shapes, types, minimum, maximum and the labels, and draw or read a few examples. It is the cheapest test in deep learning.

## Technical example

The same model and data, sorted by class, with and without shuffling. We record the accuracy on each class after the last epoch.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

class Sorted(Dataset):
    """Two overlapping groups of points. All of class 0 comes first, as in many real files."""

    def __init__(self, n=1000):
        g = torch.Generator().manual_seed(0)
        self.y = torch.cat([torch.zeros(n // 2), torch.ones(n // 2)]).long()
        self.x = torch.randn(n, 10, generator=g) + 0.5 * self.y[:, None]

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        return self.x[i], self.y[i]

ds = Sorted()
for shuffle in (True, False):
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(10, 32), nn.ReLU(), nn.Linear(32, 2))
    optimizer = torch.optim.SGD(model.parameters(), lr=0.3)
    loader = DataLoader(ds, batch_size=50, shuffle=shuffle, generator=torch.Generator().manual_seed(0))
    for epoch in range(5):
        for x, y in loader:
            optimizer.zero_grad()
            nn.functional.cross_entropy(model(x), y).backward()
            optimizer.step()
    right = model(ds.x).argmax(dim=1) == ds.y
    parts = [right[ds.y == c].float().mean().item() for c in (0, 1)]
    print(f"shuffle={shuffle!s:<6} class 0: {parts[0]:.2f}   class 1: {parts[1]:.2f}")

x, y = next(iter(DataLoader(ds, batch_size=4)))
print("one batch:", tuple(x.shape), x.dtype, "| labels", y.tolist())
```

Running it prints:

```text
shuffle=True   class 0: 0.80   class 1: 0.82
shuffle=False  class 0: 0.27   class 1: 0.98
one batch: (4, 10) torch.float32 | labels [0, 0, 0, 0]
```

Without shuffling, the last batches of every epoch contain only class 1, so the model ends each epoch by forgetting class 0. The last line shows how a look at one batch would have revealed it: four labels, all the same.

## Real-life scenario

A team trains on a million product photos. The GPU costs money by the hour and its use is at 20%. They plan to rent a faster one. What if they time the loader alone first? It needs 80% of each epoch, because every photo is opened at full camera size and shrunk on the fly. They shrink all photos once, save the small copies, and use four workers. An epoch now takes a quarter of the time, on the same GPU. The faster GPU would have waited just as long.

## Common mistakes

- `shuffle=False` for training on a sorted file.
- Validation data that computes its own mean or vocabulary.
- Treating zeros as padding.
- Averaging batch losses without weighting the smaller last batch.
- Opening all images in `__init__` and running out of memory.

## Check yourself

1. Which three things would you print from the first batch of a text dataset?
2. Why pad to the longest example in the *batch* instead of in the whole dataset?
3. What if your `__getitem__` returns a random crop also for the validation data?
4. An epoch takes 100 seconds, and the loader alone takes 90. What is the largest speed-up a faster GPU could give?
