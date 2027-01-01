# Worked examples: PyTorch fundamentals

The numbers come from the lesson snippets and from my own run of the project. Lesson data is synthetic. The project data is real.

## Example 1. A loss that falls and a model that knows nothing

With a missing `squeeze`, the loss went from 13.8 to 5.23 and stopped. All three weights were 0.0 instead of 2.0, -1.0 and 0.5.

**Scenario.** Your regression model predicts almost the same number for everybody. *What do you check before changing the model?* Print the shapes of `pred` and `y` just before the loss. `(200, 1)` and `(200,)` explain everything.

## Example 2. Which shape comes out?

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch

a = torch.zeros(8, 1, 5)
b = torch.zeros(7, 1)
print(tuple((a - b).shape))
print(tuple((torch.zeros(32, 1) - torch.zeros(32)).shape))
print(tuple(torch.zeros(2, 3, 4).permute(2, 0, 1).shape), tuple(torch.zeros(2, 3, 4).flatten(0, 1).shape))
```

It prints:

```text
(8, 7, 5)
(32, 32)
(4, 2, 3) (6, 4)
```

**Scenario.** *What if you guess before running it?* Do that, on paper, every day for a week. Ten minutes a day makes most shape errors obvious at first sight.

## Example 3. 18 parameters instead of 114

A model with its layers in a plain list reached an accuracy of 0.73. With `ModuleList` it reached 1.00. Nothing crashed in either case.

**Scenario.** A model learns "a little". *What is the ten-second check?* Count its parameters and compare the number with your paper.

## Example 4. The class that was forgotten

Trained on a sorted file without shuffling: 0.27 on class 0 and 0.98 on class 1. With shuffling: 0.80 and 0.82.

**Scenario.** The average accuracy is 0.62, and somebody suggests a larger model. *What would you show them?* Accuracy per class, and the labels of the last batch of an epoch.

## Example 5. The first step after a restart

With the optimizer state, the first step after a restart had an average size of 0.0019. Without it, the size was 0.0100, about five times as large.

**Scenario.** The loss curve of a colleague has a small bump every night at 2 a.m. *What happens at 2 a.m.?* The machine restarts, and the checkpoint contains only the weights.

## Example 6. When the network does not win

On the project's `cancer` table, logistic regression reached 0.974 and a small network 0.970, as a mean over 5 seeds. On `digits` it was 0.975 against 0.976.

**Scenario.** Your manager asks for "deep learning" on a table with 569 rows. *What do you recommend?* The simple model, with these numbers. Then name the cases where the network will pay off: images, sound, text, or far more data.

## Example 7. The (3, 1) minus (3,) trap, in NumPy

NumPy and PyTorch broadcast the same way. A model returns one column and the labels are a flat array; the predictions are perfect.

```python
import numpy as np

pred = np.array([[2.0], [4.0], [6.0]])      # (3, 1): what a model with one output gives
y = np.array([2.0, 4.0, 6.0])               # (3,): the labels

wrong = pred - y                            # broadcasts to (3, 3), no error
right = pred.squeeze(1) - y                 # (3,)
print("shapes:", pred.shape, y.shape, "->", wrong.shape)
print("mse, wrong:", float(np.mean(wrong**2)))
print("mse, right:", float(np.mean(right**2)))
print(wrong)
```

It prints:

```text
shapes: (3, 1) (3,) -> (3, 3)
mse, wrong: 5.333333333333333
mse, right: 0.0
[[ 0. -2. -4.]
 [ 2.  0. -2.]
 [ 4.  2.  0.]]
```

**Scenario.** The difference silently becomes a 3 by 3 table of every prediction minus every label, so a perfect model gets a loss of 5.33. With `squeeze(1)` the loss is 0. This is example 1 of this module, small enough to see all nine numbers. *What if* you had tested with a batch of 1? `(1, 1) - (1,)` gives `(1, 1)` and the loss is correct, so the test passes and the bug waits for real batches. Test with sizes that are all different, and assert the shape before the loss.

## Example 8. Transpose moves axes, reshape re-reads numbers

Images from a library arrive as `(batch, height, width, channels)`. PyTorch's convolutions want `(batch, channels, height, width)`. Two ways to get that shape.

```python
import numpy as np

# Two tiny RGB images, channels last (B, H, W, C), as an image library gives them.
img = np.arange(2 * 2 * 3 * 3).reshape(2, 2, 3, 3)
print("red channel of image 0:")
print(img[0, :, :, 0])

good = img.transpose(0, 3, 1, 2)            # (B, C, H, W): the axes move, pixels stay together
bad = img.reshape(2, 3, 2, 3)               # same shape, but the numbers are re-read in order
print("after transpose, channel 0:")
print(good[0, 0])
print("after reshape, 'channel' 0:")
print(bad[0, 0])
print("same shape:", good.shape == bad.shape, "| same numbers:", np.array_equal(good, bad))
```

It prints:

```text
red channel of image 0:
[[ 0  3  6]
 [ 9 12 15]]
after transpose, channel 0:
[[ 0  3  6]
 [ 9 12 15]]
after reshape, 'channel' 0:
[[0 1 2]
 [3 4 5]]
same shape: True | same numbers: False
```

**Scenario.** After `transpose`, channel 0 of image 0 is still the red channel, with every pixel in its place. After `reshape` the shape is also right, but the "channel" is a mix of the first numbers in memory: red, green and blue of neighbouring pixels. Nothing fails. *What if* you train on the reshaped images? The network still learns something, because the numbers are consistent from image to image, and you lose a few points of accuracy that nobody can explain. Use `permute` (PyTorch) or `transpose` (NumPy) to change the order of axes; use `reshape` only to merge or split axes that are next to each other.

## Example 9. A DataLoader in nine lines

What a shuffling loader does, without PyTorch: 10 rows, batches of 4, a new order in every epoch from one seeded generator.

```python
import numpy as np


def batches(n, batch_size, seed, drop_last=False):
    rng = np.random.default_rng(seed)
    while True:                              # one epoch per round, a new order each time
        order = rng.permutation(n)
        stop = n - n % batch_size if drop_last else n
        yield [order[i:i + batch_size].tolist() for i in range(0, stop, batch_size)]


epochs = batches(n=10, batch_size=4, seed=0)
for epoch in range(2):
    plan = next(epochs)
    print(f"epoch {epoch}: {plan}")
    print(f"  sizes {[len(b) for b in plan]}, every row once: {sorted(sum(plan, [])) == list(range(10))}")
print("drop_last:", next(batches(10, 4, seed=0, drop_last=True)))
```

It prints:

```text
epoch 0: [[4, 6, 2, 7], [3, 5, 9, 0], [8, 1]]
  sizes [4, 4, 2], every row once: True
epoch 1: [[2, 9, 3, 6], [0, 4, 8, 7], [5, 1]]
  sizes [4, 4, 2], every row once: True
drop_last: [[4, 6, 2, 7], [3, 5, 9, 0]]
```

**Scenario.** Each epoch visits every row exactly once, in a new order, and the last batch holds the 2 rows that are left. With `drop_last=True` those two rows are skipped for this epoch, so every batch has the same size. The same seed gives the same plans again, which is what makes a run repeatable. *What if* you create a new generator with the same seed at the start of every epoch? Every epoch then gets the *same* order, which is hardly better than no shuffling. Seed once, and let the generator move on (exercise E07).

## Example 10. Restart with the whole optimizer, or only the weights

Linear regression trained with momentum for 20 steps, then "saved". Continue two steps without a restart, after a restart with the velocity, and after a restart with the weights only.

```python
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(size=(64, 3))
y = X @ np.array([2.0, -1.0, 0.5])


def step(w, v, lr=0.05, beta=0.9):
    g = 2 * X.T @ (X @ w - y) / len(y)
    v = beta * v + g
    return w - lr * v, v


w, v = np.zeros(3), np.zeros(3)
for _ in range(20):
    w, v = step(w, v)
saved_w, saved_v = w.copy(), v.copy()          # the checkpoint

w_all, _ = step(*step(saved_w, saved_v))          # two more steps, no restart
w_full, _ = step(*step(saved_w.copy(), saved_v.copy()))        # restart with the optimizer state
w_weights_only, _ = step(*step(saved_w.copy(), np.zeros(3)))   # restart with the weights only
print("no restart:          ", np.round(w_all, 6).tolist())
print("restart, full state: ", np.round(w_full, 6).tolist(), np.array_equal(w_all, w_full))
print("restart, weights only:", np.round(w_weights_only, 6).tolist(), np.array_equal(w_all, w_weights_only))
```

It prints:

```text
no restart:           [1.92306, -0.636751, 0.53817]
restart, full state:  [1.92306, -0.636751, 0.53817] True
restart, weights only: [1.672303, -0.808505, 0.453722] False
```

**Scenario.** With the velocity saved, the result is identical to the last bit. With the weights only, the momentum starts again at zero, and after two steps the weights are already different in the first decimal. Adam keeps two such arrays per weight, so it forgets even more. *What if* you only compare the loss after the restart with the loss before? A small bump looks harmless. But the run is no longer the run you planned, and you cannot reproduce it. Save the optimizer state, the step and the random state with the weights (exercise E08).
