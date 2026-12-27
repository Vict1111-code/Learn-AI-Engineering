# Worked examples: five small models, honestly measured

Each example is a whole small step, with the code, the number it produces, and the "what if" that makes the lesson stick. Read the code first and predict the output before you run it.

## Example 1. A split that does not leak

The wall from lesson 1, in four lines. Fixed seed, no overlap.

```python
import random

def split(n, test_fraction, seed):
    order = list(range(n)); random.Random(seed).shuffle(order)
    cut = round(n * (1 - test_fraction))
    return sorted(order[:cut]), sorted(order[cut:])

tr, te = split(8, 0.25, seed=7)
print("train:", tr, "test:", te, "overlap:", sorted(set(tr) & set(te)))
```

It prints:

```text
train: [0, 2, 3, 4, 6, 7] test: [1, 5] overlap: []
```

**What if** you shuffled without a seed? Every run gives a different split and a different score, and you could never reproduce, or trust, a result.

## Example 2. The baseline you must beat

Before any model, know what "do nothing clever" scores. For a rare positive class, always predicting the majority is a high bar on accuracy and a floor of zero on recall.

```python
import numpy as np

y = np.array([0]*95 + [1]*5)          # 5% positives
majority = 0
acc = float(np.mean(y == majority))
recall = float(np.mean(y[y == 1] == majority))   # caught positives / positives
print("majority-class accuracy:", acc)
print("recall on the positive class:", recall)
```

It prints:

```text
majority-class accuracy: 0.95
recall on the positive class: 0.0
```

**What if** you reported only accuracy? Your "95% model" catches none of the thing you built it for. A real model has to beat the baseline on the measure that matters, not on accuracy.

## Example 3. Nearest centroid, fit and predict

The model from lesson 2, end to end, on clean blobs.

```python
import numpy as np

X = np.array([[0.,0.],[0.,1.],[1.,0.], [9.,9.],[9.,8.],[8.,9.]])
y = np.array([0,0,0, 1,1,1])
labels = np.unique(y)
centres = np.array([X[y==c].mean(axis=0) for c in labels])
q = np.array([[1.,1.],[8.,8.]])
d = np.linalg.norm(q[:,None,:] - centres[None,:,:], axis=2)
print("centres:", centres.tolist())
print("predictions:", labels[d.argmin(axis=1)].tolist())
```

It prints:

```text
centres: [[0.3333333333333333, 0.3333333333333333], [8.666666666666666, 8.666666666666666]]
predictions: [0, 1]
```

**What if** the two classes overlapped instead of sitting in clean corners? The centres would be close, and points between them would be guesses. The model always answers; it does not tell you it is unsure.

## Example 4. Precision and recall from counts

Lesson 3's four boxes, turned into the two numbers that matter.

```python
def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2*p*r/(p+r) if p+r else 0.0
    return round(p,2), round(r,2), round(f1,2)

print("few false alarms, misses a lot:", prf(tp=20, fp=2, fn=80))
print("catches everything, noisy:    ", prf(tp=98, fp=900, fn=2))
```

It prints:

```text
few false alarms, misses a lot: (0.91, 0.2, 0.33)
catches everything, noisy:     (0.1, 0.98, 0.18)
```

**What if** you chose a model on F1 alone? Both of these are poor in different ways; F1 flags that. The choice between "quiet but misses" and "loud but catches" is a cost decision, not a number a formula hands you.

## Example 5. One planted point moves the boundary

Lesson 6's poisoning, at its smallest. A single extreme example drags an averaging model's centre.

```python
import numpy as np

clean = np.array([[1.,1.],[1.,2.],[2.,1.]])
poisoned = np.vstack([clean, [[20., 20.]]])
print("clean centre:   ", clean.mean(axis=0).tolist())
print("poisoned centre:", poisoned.mean(axis=0).tolist())
```

It prints:

```text
clean centre:    [1.3333333333333333, 1.3333333333333333]
poisoned centre: [6.0, 6.0]
```

**What if** this were the "normal" class in a detector, and the attacker added the far point on purpose? The centre moves toward the attacker's territory, so their inputs start landing near "normal". One example, no runtime breach, and the boundary has moved.
