# Worked examples: Regularization and debugging

The digits are real data. The other examples use synthetic data with fixed seeds. All numbers come from the lesson snippets.

## Example 1. How much does a brake help?

| Test accuracy, mean of 3 seeds | 100 clean images | 500 images, 40% wrong labels |
|---|---|---|
| Nothing | 0.90 | 0.66 |
| Dropout 0.5 | 0.90 | 0.81 |
| Weight decay 3 | 0.89 | 0.72 |
| Noise on the images | 0.91 | 0.82 |
| Early stopping | 0.90 | 0.90 |
| Ten times more images | 0.97 | not tested |

**Scenario.** Your validation score is disappointing. *What do you try first?* Look at 100 training labels. If many are wrong, early stopping and relabelling will help. If they are clean, get more data.

## Example 2. Two diseases, one number

Double softmax ended at a loss of 0.78, a learning rate that was far too high at 0.80.

**Scenario.** *What if you only see the final loss in a table?* You cannot tell them apart. The largest gradient norm was 0.4 in the first and more than 75,000 in the second.

## Example 3. The floor of the double softmax

```python
import math

for k in (2, 4, 10, 1000):
    best = -math.log(math.e / (math.e + k - 1))
    print(f"{k:>5} classes: guessing {math.log(k):.2f}, best possible with a double softmax {best:.2f}")
```

It prints:

```text
    2 classes: guessing 0.69, best possible with a double softmax 0.31
    4 classes: guessing 1.39, best possible with a double softmax 0.74
   10 classes: guessing 2.30, best possible with a double softmax 1.46
 1000 classes: guessing 6.91, best possible with a double softmax 5.91
```

**Scenario.** A 10-class model is stuck at a loss of 1.47 with an accuracy of 97%. *What do you search for?* The word `softmax` in the model.

## Example 4. The rare class that was too easy

In run 5 of the exercise, the inputs are pure noise. With rows repeated *before* the split, validation shows a balanced accuracy of 0.89. With the split first, 0.48.

**Scenario.** *What if nobody knew that the data was noise?* The model would go into production. The random label test finds this leak in one run: shuffle the labels, and validation is still far too good.

## Example 5. A comment that lies

`h.detach()  # saves memory` was true. It also stopped the first layer from learning. Accuracy: 0.65 with it, 0.94 without.

**Scenario.** The code has a comment, and it looks intentional. *Do you trust it?* Trust the check: which parameters received a gradient?

## Example 6. The right value with a broken gradient

`torch.where(x > 0, x.sqrt(), 0)` returns 0 at `x = 0`, and its gradient there is `nan`.

**Scenario.** The loss of step 812 is fine and the loss of step 813 is `nan`. *Where do you look?* In the *backward* pass of step 812: roots, norms, divisions and `where`. Then switch on anomaly detection for this one batch.

## Example 7. Why dropout divides by 1 − p

Lesson 1 says that dropout scales the numbers it keeps. Here is why, with a layer whose outputs are all 2.

```python
import numpy as np

rng = np.random.default_rng(0)
x = np.full(100_000, 2.0)                             # one layer's outputs, all equal to 2 for clarity
p = 0.5
keep = rng.random(x.shape) >= p

print("without dropout, mean:", x.mean())
print("dropout, no rescale:  ", round((x * keep).mean(), 3))
print("dropout, / (1 - p):   ", round((x * keep / (1 - p)).mean(), 3))
print("share of zeros:       ", round(1 - keep.mean(), 3))
```

It prints:

```text
without dropout, mean: 2.0
dropout, no rescale:   0.998
dropout, / (1 - p):    1.996
share of zeros:        0.501
```

Without the rescale, the next layer receives half of its usual signal in training, and all of it in prediction. With the rescale, the average is the same in both modes, and switching dropout off at prediction time needs no other change.

**Scenario.** A model of bus arrival times is fine in the notebook and predicts twice the real delay in the app. *What if* someone wrote their own dropout and forgot the division? Training saw half the signal, the app sees all of it. Check the mean of a layer's output in both modes: it should match.

## Example 8. Early stopping, one epoch at a time

The validation losses of one run, and the rule "stop after 3 epochs without a better loss, keep the best weights".

```python
val = [1.20, 0.95, 0.81, 0.74, 0.72, 0.73, 0.71, 0.75, 0.78, 0.83, 0.90]
patience, min_delta = 3, 0.0

best, best_epoch, waited = float("inf"), None, 0
for epoch, loss in enumerate(val):
    if loss < best - min_delta:
        best, best_epoch, waited = loss, epoch, 0
    else:
        waited += 1
    if waited == patience:
        print(f"stop after epoch {epoch}: no better loss for {patience} epochs")
        break
print(f"keep the weights of epoch {best_epoch} (validation loss {best})")
print(f"the last loss was {val[epoch]}, which is {val[epoch] / best - 1:.0%} worse")
```

It prints:

```text
stop after epoch 9: no better loss for 3 epochs
keep the weights of epoch 6 (validation loss 0.71)
the last loss was 0.83, which is 17% worse
```

The loss was nearly flat from epoch 4 to 6 and rose after that. The rule waited three epochs past the best one, stopped, and went back to epoch 6. The weights of the last epoch would have been 17 % worse.

**Scenario.** Your run saved only the *last* checkpoint. *What if* you stop early but cannot go back? Then early stopping gives you the weights of epoch 9, not epoch 6, and most of its benefit is lost. Save the best checkpoint whenever the validation loss improves.

## Example 9. Where nan is born

Lesson 4 lists a few birthplaces of `nan`. Here they are, one line each, followed by the classic case: a softmax of a large score.

```python
import numpy as np

with np.errstate(all="ignore"):                       # the warnings are real; we only silence them to read the values
    big = np.exp(np.float64(1000))
    print("exp(1000)     =", big)
    print("inf - inf     =", big - big)
    print("0 / 0         =", np.float64(0) / np.float64(0))
    print("log(0)        =", np.log(np.float64(0)))
    print("sqrt(-1)      =", np.sqrt(np.float64(-1)))
    print("nan + 1, nan > 0:", np.nan + 1, np.nan > 0)
    z = np.array([1000.0, 0.0])
    naive = np.exp(z) / np.exp(z).sum()
    stable = np.exp(z - z.max()) / np.exp(z - z.max()).sum()
    print("softmax, naive :", naive)
    print("softmax, stable:", stable)
```

It prints:

```text
exp(1000)     = inf
inf - inf     = nan
0 / 0         = nan
log(0)        = -inf
sqrt(-1)      = nan
nan + 1, nan > 0: nan False
softmax, naive : [nan  0.]
softmax, stable: [1. 0.]
```

`exp(1000)` gives `inf`, and `inf - inf` or `inf / inf` gives `nan`. The naive softmax computes exactly that. The stable one subtracts the largest score first, which changes nothing mathematically and keeps every number small. Note also that `nan > 0` is `False`: a check like `if loss > 100: stop` never fires on `nan`.

**Scenario.** A training loop has the line `if loss > 1e4: break`. *What if* the loss becomes `nan`? The comparison is `False`, the loop goes on, and the next step writes `nan` into every weight. Use `math.isfinite(loss)` instead.

## Example 10. The first loss is a free test

An untrained ten-class network should start at the cost of guessing, `log(10)`. The size of its first scores decides whether it does.

```python
import numpy as np

rng = np.random.default_rng(1)
y = rng.integers(0, 10, size=2000).tolist()           # ten classes

def first_loss(scale):
    Z = rng.normal(size=(2000, 10)) * scale           # the scores of an untrained network
    Z = Z - Z.max(axis=1, keepdims=True)
    log_p = Z - np.log(np.exp(Z).sum(axis=1, keepdims=True))
    return -log_p[np.arange(2000), y].mean()

print(f"what guessing costs: log(10) = {np.log(10):.2f}")
for scale in (0.01, 1.0, 10.0, 50.0):
    print(f"scores of size {scale:>5}: first loss {first_loss(scale):6.2f}")
```

It prints:

```text
what guessing costs: log(10) = 2.30
scores of size  0.01: first loss   2.30
scores of size   1.0: first loss   2.73
scores of size  10.0: first loss  15.53
scores of size  50.0: first loss  77.43
```

With small scores, the first loss is almost exactly 2.30. With scores of size 10 it is 15.5: the network starts out confidently wrong, and the first steps are spent undoing that instead of learning. This is check 1 of E04, and it takes one forward pass.

**Scenario.** A first loss of 23 on a ten-class problem. *What if* you ignore it and start the ten-hour run? The usual causes are inputs that were not scaled (E06), a last layer with a large initialization, or a loss that receives probabilities instead of scores. Each costs one print to find.
