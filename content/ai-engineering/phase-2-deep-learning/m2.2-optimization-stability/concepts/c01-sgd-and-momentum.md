---
id: c01
title: "SGD and momentum: rolling down the right valley"
minutes: 60
---

## In plain words

Imagine walking down a dark hill to a village at the bottom, feeling the slope with your feet. Plain gradient descent takes one step downhill at a time, and in a narrow valley it keeps bumping from one side to the other. Momentum is like pushing a wheelbarrow: it keeps rolling in the direction it was already going, so the side-to-side bumps cancel out and the forward motion adds up. The length of each step is your stride. Too short and you arrive tomorrow; too long and you jump over the village and up the other hill. The one thing to remember: the stride matters more than anything else, so try several before you trust one.

## Concept

Backpropagation tells you which way is downhill. The **optimizer** decides how to walk. The simplest one, **stochastic gradient descent (SGD)**, takes a small step against the gradient of each mini-batch. **Momentum** gives the walker some weight: it keeps part of its previous speed, so it rolls through small bumps and stops zigzagging. The size of the step is the **learning rate**, and it is the most important number you will tune. If you have time to tune only one thing, tune this.

## Deep dive

**Why mini-batches?** The gradient of all the data is exact and slow. The gradient of 64 examples is noisy, costs a tiny fraction, and points roughly the right way. Many cheap, rough steps beat a few perfect ones. "Stochastic" only means that the batch is random. Shuffle the data every epoch, or the model will swing with the order of the file.

**What the learning rate does.** Too small, and training is slow, and you may stop long before it is finished. Too large, and each step jumps over the valley to a higher point on the other side: the loss grows until it is `nan`. In between, a larger rate is usually better, up to the edge where it breaks.

**The ravine problem.** Real loss surfaces are steep in some directions and nearly flat in others. The steep direction sets the limit for the learning rate, because that is where it would blow up. The flat direction then crawls. The ratio between the steepest and the flattest curve is called the **condition number**. Scaling your inputs (Module 1.2) lowers it for free.

**What momentum does.** The rule has two lines:

`v = momentum * v + gradient`, then `weights = weights - lr * v`

In the steep direction the gradients change sign at every step, so they cancel in `v`. In the flat direction they agree, so they add up. With a momentum of 0.9 and a steady gradient, the speed grows to `1 / (1 - 0.9) = 10` times a single step. So if you turn momentum on, lower the learning rate. Forgetting this is a classic way to break a working run.

**How much momentum?** 0.9 is a good start. A very high value such as 0.99 rolls past the goal and swings around it for a long time.

**Batch size and learning rate move together.** A larger batch gives a less noisy gradient and usually tolerates a larger learning rate. If you change the batch size, look at the learning rate again. Do not carry over the old one.

**Search on a scale of multiples.** Try 0.001, 0.003, 0.01, 0.03, 0.1, not 0.01, 0.02, 0.03. The useful range covers several powers of ten. You build such a sweep in Exercise E03.

## Technical example

This is the smallest possible ravine: one direction is 50 times steeper than the other. We count the steps needed to get close to the bottom.

```python
import numpy as np

curvature = np.array([1.0, 50.0])            # loss = half the sum of curvature * w**2

def steps_needed(lr, momentum, limit=5000):
    w, v = np.array([1.0, 1.0]), np.zeros(2)
    for step in range(1, limit + 1):
        v = momentum * v + curvature * w      # the gradient is curvature * w
        w = w - lr * v
        loss = 0.5 * (curvature * w ** 2).sum()
        if loss > 1e6:
            return "diverged"
        if loss < 1e-4:
            return step
    return "not reached"

print("learning rate   momentum: 0      0.9     0.99")
for lr in (0.001, 0.01, 0.03, 0.041):
    print(f"{lr:<13} " + "".join(f"{steps_needed(lr, m):>10}" for m in (0, 0.9, 0.99)))
```

Running it prints:

```text
learning rate   momentum: 0      0.9     0.99
0.001               4257       392       650
0.01                 424        91       613
0.03                 140        84       533
0.041           diverged        69       703
```

Read a column downward: a larger learning rate helps, until it suddenly fails. The limit here is `2 / 50 = 0.04`, set by the steep direction alone. Now read across. Momentum 0.9 is about ten times faster at the smallest rate, and it still works where plain SGD explodes. Momentum 0.99 is slow for the opposite reason: it overshoots and swings.

## Real-life scenario

A team trains a crop-disease model with SGD at a learning rate of 0.1, without momentum. It is slow, so a colleague adds `momentum=0.9` and starts a run overnight. In the morning the loss is `nan`. They conclude that "momentum does not work for our data". What if they had remembered the factor of ten? The new run took steps up to ten times longer in steady directions. With a learning rate of 0.01 to 0.03, momentum would probably have saved them days. One changed setting was really two.

## Common mistakes

- Turning on momentum without lowering the learning rate.
- Testing learning rates in small equal steps instead of multiples.
- Judging a learning rate by the final loss alone, without looking at the curve.
- Not shuffling the training data.
- Blaming the model before trying three learning rates.

## Check yourself

1. A run ends with a high loss. Which two shapes could its curve have, and what would you do in each case?
2. You move from momentum 0.9 to 0.95 with the same learning rate. By what factor does the top speed change?
3. What if you scale the inputs of the ravine so both directions are equally steep? Would you still need momentum?
4. Why can noisy gradients from small batches train faster than exact ones?
