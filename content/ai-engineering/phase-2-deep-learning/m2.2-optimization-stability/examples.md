# Worked examples: Optimization and training stability

The numbers come from the lesson snippets and from my own run of the project. The digits are real data. The other examples are synthetic.

## Example 1. The edge of the cliff

In the ravine of lesson 1, plain SGD needs 140 steps at a learning rate of 0.03 and diverges at 0.041.

**Scenario.** You found a learning rate that works well, and you want to "play it a little safer *and* a little faster". *What if you go 40% higher?* You may fall off. The best rate often sits close to the edge, so for a long and expensive run choose a value somewhat below the best one in your sweep.

## Example 2. The unfair duel

On the digits, all with a constant rate and 3 seeds, validation accuracy:

| Learning rate | SGD | Adam |
|---|---|---|
| 0.01 | 0.812 | 0.976 |
| 0.1 | 0.962 | 0.879 |

**Scenario.** One colleague tests both at 0.01 and says Adam is far better. Another tests both at 0.1 and says SGD is far better. *Who is right?* Neither. Each compared a tuned optimizer with an untuned one. At their own best rates (0.3 and 0.01) both reach 0.976.

## Example 3. Eight tuned entries

| Entry | Best rate | Test accuracy (5 seeds) | Spread |
|---|---|---|---|
| SGD | 0.3 | 0.973 | 0.002 |
| Momentum | 0.1 | 0.978 | 0.004 |
| Adam | 0.01 | 0.980 | 0.005 |
| AdamW | 0.01 | 0.980 | 0.003 |
| SGD, warmup and cosine | 0.3 | 0.972 | 0.002 |
| Momentum, warmup and cosine | 0.1 | 0.979 | 0.002 |
| Adam, warmup and cosine | 0.01 | 0.980 | 0.003 |
| AdamW, warmup and cosine | 0.03 | 0.980 | 0.002 |

Logistic regression, with no tuning: 0.972.

**Scenario.** *Which one do you recommend?* Momentum and both Adams are the same within the noise. Plain SGD is slightly behind. A fair sentence is: "Use AdamW because it is easy to tune. Do not expect better accuracy from it here." And the baseline asks a harder question: is a network worth it on this small task?

## Example 4. A schedule can rescue a rate that is too high

Momentum at a rate of 0.3 ended with a training loss of 0.112. With warmup and cosine, the same top rate reached 0.006.

**Scenario.** *What if you had tested the schedule only at a low rate?* At 0.01 the schedule made things worse (0.173 instead of 0.095), because the average rate is about half the top. A schedule changes which rate is best, so tune again.

## Example 5. One bad batch

A single unscaled batch threw accuracy from 0.974 to 0.185. With clipping, it went from 0.973 to 0.980. The gradient norm was 45 instead of the usual 0.31.

**Scenario.** *What alarm would you set?* For example, warn when the norm is more than 10 times its recent median. It would have fired once in 400 steps, on exactly the right batch.

## Example 6. A customer who changes with the company

In prediction mode a customer aged 70 has a normalized value of 2.01. In training mode the value is 2.65 among young people and -2.65 among old ones.

**Scenario.** Support reports that "the app gives different answers for the same person". *What do you test first?* Score one row alone, then inside a batch. If the results differ, look for a missing `model.eval()`.

## Example 7. SGD and momentum in a ravine

The bowl `0.5 * (x**2 + 50 * y**2)` is 50 times steeper across than along: the ravine of lesson 1. Count the steps until both coordinates are within 0.001 of the bottom.

```python
import numpy as np

A = np.array([1.0, 50.0])                 # a ravine: gentle one way, steep the other


def run(lr, momentum, steps=500):
    x, v = np.array([5.0, 1.0]), np.zeros(2)
    for step in range(1, steps + 1):
        v = momentum * v + A * x          # the gradient of 0.5 * sum(A * x**2)
        x = x - lr * v
        if not np.all(np.isfinite(x)) or np.abs(x).max() > 1e6:
            return "diverged"
        if np.abs(x).max() < 1e-3:
            return f"{step} steps"
    return "not there after 500 steps"


for name, lr, beta in (("SGD", 0.020, 0.0), ("SGD", 0.039, 0.0), ("SGD", 0.041, 0.0),
                       ("momentum 0.9", 0.020, 0.9), ("momentum 0.9", 0.039, 0.9)):
    print(f"{name:<13} lr {lr:.3f}: {run(lr, beta)}")
```

It prints:

```text
SGD           lr 0.020: 422 steps
SGD           lr 0.039: 215 steps
SGD           lr 0.041: diverged
momentum 0.9  lr 0.020: 129 steps
momentum 0.9  lr 0.039: 89 steps
```

**Scenario.** Plain SGD needs 422 steps at a rate of 0.02 and 215 at 0.039, and diverges at 0.041: the steep direction limits the rate (2/50 = 0.04), and the gentle one then crawls. Momentum gets there in 129 steps at 0.02 and 89 at 0.039, because the zigzag cancels and the forward speed adds up. *What if* you compare SGD and momentum at the same rate of 0.041? SGD diverges and momentum does not, so a careless comparison would call momentum "stable" and SGD "broken". They have different safe ranges: tune each one.

## Example 8. Adam's first three steps by hand

One weight, learning rate 0.01, the default betas. Follow `m`, `s` and their corrected versions for three gradients, then try a gradient 1,000 times larger.

```python
import math

b1, b2, lr, eps = 0.9, 0.999, 0.01, 1e-8
m = s = 0.0
for t, g in enumerate([4.0, 4.0, -1.0], start=1):
    m = b1 * m + (1 - b1) * g
    s = b2 * s + (1 - b2) * g * g
    m_hat, s_hat = m / (1 - b1**t), s / (1 - b2**t)
    step = lr * m_hat / (math.sqrt(s_hat) + eps)
    print(f"t={t} g={g:+.1f}  m={m:+.3f} m_hat={m_hat:+.3f}  s={s:.4f} s_hat={s_hat:.3f}  step={step:+.4f}")

g = 4000.0                                 # a gradient 1,000 times larger
m, s = (1 - b1) * g, (1 - b2) * g * g
print(f"first step for g={g:.0f}: {lr * (m / (1 - b1)) / (math.sqrt(s / (1 - b2)) + eps):+.4f}")
```

It prints:

```text
t=1 g=+4.0  m=+0.400 m_hat=+4.000  s=0.0160 s_hat=16.000  step=+0.0100
t=2 g=+4.0  m=+0.760 m_hat=+4.000  s=0.0320 s_hat=16.000  step=+0.0100
t=3 g=-1.0  m=+0.584 m_hat=+2.155  s=0.0330 s_hat=10.995  step=+0.0065
first step for g=4000: +0.0100
```

**Scenario.** Without the correction `m` would be 0.4 on the first step instead of 4.0. With it, the first two steps are exactly the learning rate, 0.01. When the gradient changes sign, the step shrinks to 0.0065 because the average direction is less sure. A gradient of 4,000 gives the same first step of 0.01. *What if* your loss is measured in naira instead of thousands of naira? With SGD every gradient is 1,000 times larger and you must retune the rate. Adam barely notices, which is a large part of why it is so easy to use.

## Example 9. A warmup and cosine schedule, drawn in text

The schedule of exercise E02 with a top rate of 3e-4, 100 warmup steps, 1,000 steps in all and a floor of 3e-5. Each `#` is 1e-5.

```python
import math


def lr_at(step, max_lr=3e-4, warmup=100, total=1000, min_lr=3e-5):
    if step < warmup:
        return max_lr * (step + 1) / warmup
    if step >= total:
        return min_lr
    x = (step - warmup) / (total - warmup)
    return min_lr + 0.5 * (max_lr - min_lr) * (1 + math.cos(math.pi * x))


for step in (0, 9, 49, 99, 100, 325, 550, 775, 999, 1200):
    rate = lr_at(step)
    print(f"step {step:>4}: lr {rate:.2e}  {'#' * round(rate / 1e-5)}".rstrip())
```

It prints:

```text
step    0: lr 3.00e-06
step    9: lr 3.00e-05  ###
step   49: lr 1.50e-04  ###############
step   99: lr 3.00e-04  ##############################
step  100: lr 3.00e-04  ##############################
step  325: lr 2.60e-04  ##########################
step  550: lr 1.65e-04  ################
step  775: lr 6.95e-05  #######
step  999: lr 3.00e-05  ###
step 1200: lr 3.00e-05  ###
```

**Scenario.** The rate climbs in a straight line for 100 steps, then falls slowly along a cosine and lands exactly on the floor at step 1,000. It stays there if training goes on. Half of the run is spent above 1.65e-4. *What if* the warmup were only 1 step? The first update would use the full 3e-4 on random weights, where gradients are large and unreliable. That is exactly when a transformer's loss spikes. A few hundred steps of warmup cost almost nothing.

## Example 10. Clip the length, not each number

A bad batch gives the gradient `(30, 40, 0.5)`, of length 50. Shorten it to length 1 in two ways, and measure how much of its direction survives (1.0 means the same direction).

```python
import numpy as np

g = np.array([30.0, 40.0, 0.5])            # one bad batch
norm = float(np.linalg.norm(g))


def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


by_norm = g * min(1.0, 1.0 / norm)          # clip the common length to 1
by_value = np.clip(g, -1.0, 1.0)            # clip each number to [-1, 1]
print(f"norm before: {norm:.2f}")
print(f"clip by norm:  {np.round(by_norm, 4).tolist()}, length {np.linalg.norm(by_norm):.2f}, direction kept {cosine(g, by_norm):.3f}")
print(f"clip by value: {by_value.tolist()}, length {np.linalg.norm(by_value):.2f}, direction kept {cosine(g, by_value):.3f}")
```

It prints:

```text
norm before: 50.00
clip by norm:  [0.6, 0.8, 0.01], length 1.00, direction kept 1.000
clip by value: [1.0, 1.0, 0.5], length 1.50, direction kept 0.937
```

**Scenario.** Clipping by the norm divides everything by 50: the step is short and points exactly the same way. Clipping each number to [-1, 1] gives `(1, 1, 0.5)`, which is longer than allowed and points somewhere else. The small third number now counts half as much as the others. *What if* the gradient has millions of numbers, as in a real model? Per-value clipping quietly changes the direction of every large update. Use `clip_grad_norm_` (one norm over all parameters), and log the norm before clipping: it is your early warning.
