---
id: c03
title: "Schedules, warmup and clipping: start gently, land softly"
minutes: 60
---

## In plain words

A danfo driver leaving the park in the morning starts slowly, because the engine is cold and the road is crowded. On the expressway he goes fast. Near the last bus stop he slows down again, so he can stop exactly at the right place. A learning rate schedule drives a training run the same way: a gentle start, a fast middle and a soft landing. Gradient clipping is the seat belt: when the bus hits a pothole, it keeps the passengers in their seats. The one thing to remember: start gently, land softly, and never let one bad bump throw the whole run.

## Concept

One learning rate is rarely right for a whole run. At the start the network is random and fragile, so large steps can wreck it. In the middle you want to move fast. At the end you want small steps to settle into the valley. A **schedule** changes the learning rate over time: a short **warmup** upward, then a slow **decay** downward. **Gradient clipping** is a seat belt: when a single batch gives a huge gradient, it limits the damage.

## Deep dive

**Warmup.** Raise the learning rate in a straight line from near zero to its top value over the first steps, often 1% to 10% of the run. Two reasons: the first gradients are large and point in unreliable directions, and Adam's averages are still based on very few batches. Warmup often lets you use a top rate that would otherwise explode.

**Decay.** Near the end, the noise of the batches keeps throwing the weights around the bottom of the valley. A smaller step makes the noise smaller. **Cosine decay** is the popular choice: slow at first, faster in the middle, slow at the end. A straight line works about as well. The exact curve matters much less than the top learning rate.

**The catch.** A decaying schedule needs to know the length of the run in advance. If you stop halfway, you stop with a learning rate that is still high. If you extend a finished run, it continues with a rate of zero. Decide the length first.

**A schedule also changes the best learning rate.** The average rate of a cosine run is about half its top. So the best top value is often higher than the best constant value. If you add a schedule and keep the old rate, you may conclude that schedules do not help. Tune again.

**Clipping by the total norm.** Put all gradients of the whole model together into one long list and compute its length. If it is longer than the limit, multiply everything by the same factor. The direction stays and the step gets shorter. The order in the loop matters: backward, *then* clip, *then* step.

**Which limit?** Log the norm for a few hundred steps without clipping. Choose a limit a little above the usual values, for example around the 90th percentile. A value of 1.0 is a common default for transformers. If clipping happens at *every* step, you are really just changing the learning rate.

**The norm is your best instrument.** A steady norm is healthy. A norm that climbs slowly for hours warns you before the loss does. A single spike points to a strange batch: log its row numbers and look at them. Clipping hides the symptom, so record how often it acts.

**What clipping cannot do.** If the gradient is `nan`, its length is `nan` too, and so is everything you multiply by it. Check for this, skip the step, and investigate.

**When a run explodes, in this order:** look at the batch, look at the norm, add warmup, add clipping, and only then lower the learning rate for the whole run.

## Technical example

A small network learns handwritten digits. At step 200 one batch arrives with a realistic mistake: somebody forgot to divide the pixels, so all values are 16 times too large, and its labels are shuffled.

```python
import numpy as np
from sklearn.datasets import load_digits

X, y = load_digits(return_X_y=True)
X = X / 16

def train(clip, steps=400, lr=0.1, momentum=0.9):
    r = np.random.default_rng(0)
    p = [r.normal(0, np.sqrt(2 / 64), (64, 64)), np.zeros(64), r.normal(0, np.sqrt(2 / 64), (64, 10)), np.zeros(10)]
    v, shown, norms = [np.zeros_like(a) for a in p], [], []
    for step in range(1, steps + 1):
        i = r.choice(len(X), 64, replace=False)
        A, t = X[i], y[i]
        if step == 200:                                   # the bad batch
            A, t = A * 16, r.permutation(t)
        H = np.maximum(A @ p[0] + p[1], 0)
        Z = H @ p[2] + p[3]
        P = np.exp(Z - Z.max(axis=1, keepdims=True))
        P /= P.sum(axis=1, keepdims=True)
        P[np.arange(64), t] -= 1
        d = P / 64
        d1 = (d @ p[2].T) * (H > 0)
        g = [A.T @ d1, d1.sum(axis=0), H.T @ d, d.sum(axis=0)]
        norm = np.sqrt(sum((a ** 2).sum() for a in g))
        norms.append(norm)
        if clip and norm > clip:
            g = [a * clip / norm for a in g]
        for k in range(4):
            v[k] = momentum * v[k] + g[k]
            p[k] = p[k] - lr * v[k]
        if step in (199, 210, 400):
            Z = np.maximum(X @ p[0] + p[1], 0) @ p[2] + p[3]
            shown.append((Z.argmax(axis=1) == y).mean())
    return shown, norms

print("training accuracy     step 199   step 210   step 400")
for clip in (None, 1.0):
    shown, norms = train(clip)
    print(f"{'clip at 1.0' if clip else 'no clipping':<20}" + "".join(f"{a:>11.3f}" for a in shown))
norms = train(None)[1]
print(f"usual gradient norm: {np.median(norms[100:199]):.2f}, in the bad batch: {norms[199]:.0f}")
```

Running it prints:

```text
training accuracy     step 199   step 210   step 400
no clipping               0.974      0.185      0.954
clip at 1.0               0.973      0.980      0.997
usual gradient norm: 0.31, in the bad batch: 45
```

One bad batch out of 400 threw the unprotected model back to 18.5%, and after 200 more normal steps it was still behind where it had been before. The clipped model barely noticed. This small network could climb back. A large one often cannot, and even here half of the training was lost. The last line shows why the norm is worth logging: the bad batch announces itself.

## Real-life scenario

A team trains a translation model for four days. On day three the loss jumps from 1.9 to 7 and stays there. They restart from an old checkpoint, and it happens again at the same place. What if they had logged the gradient norm together with the batch numbers? They would have found it in minutes: one document contains 40,000 copies of the same character. They remove it, add a data check from Module 1.7, and keep clipping on for the next surprise. They also save checkpoints every hour now.

## Common mistakes

- Clipping before `backward()`, or after the step.
- Clipping every number separately, which changes the direction.
- Adding a schedule and keeping the old learning rate.
- Calling the scheduler once per epoch when it was set up for steps, or the reverse.
- Letting clipping hide a data problem for months.

## Check yourself

1. Your run is 10,000 steps with cosine decay. You stop at 5,000 because of the budget. What is wrong with comparing it to a finished 5,000-step run?
2. Clipping acts on 95% of your steps. What does that tell you?
3. What if warmup lasted for 80% of the run?
4. Why does clipping by the total norm keep the direction, and clipping each number does not?
