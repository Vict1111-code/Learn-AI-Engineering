# Worked examples: Math foundations

## Example 1. A linear layer by hand

`X = [[1, 2], [3, 4]]` (2 orders, 2 features), `W = [[1, 0, 1], [0, 1, 1]]`, `b = [10, 20, 30]`.

- `X @ W` = `[[1, 2, 3], [3, 4, 7]]`
- add `b` = `[[11, 22, 33], [13, 24, 37]]`

**Scenario.** Features are (distance in km, number of stops). Column 1 of `W` says "cost depends on distance only", column 2 "time depends on stops only", column 3 "risk depends on both". *What if you swap X and W?* With 2 x 2 and 2 x 3 shapes the error is immediate; with square shapes you would get a plausible wrong answer.

## Example 2. Checking a gradient

`f(x) = x₀² + 3x₀ + x₁²`. By hand: `∇f = (2x₀ + 3, 2x₁)`. At `x = (1, -2)` that is `(5, -4)`. A numerical check gives `(5.0000, -4.0000)` to many decimals. If your formula had `2x₀` and forgot the 3, the check would show `(2, -4)` against `(5, -4)` and point straight at the first coordinate.

## Example 3. The fraud filter, in people

Out of 100,000 transactions: 500 fraud, 99,500 honest. The filter flags 450 frauds and 995 honest ones, 1,445 flags. A flag is fraud with probability 450 / 1,445 ≈ 31%. If the bank freezes every flagged account, 69% of frozen customers are innocent.

**What would a sensible bank do?** Send an SMS confirmation instead of freezing, then freeze only if there is no reply, or if a second independent signal also fires (two flags raise the posterior sharply: this is `update_many` in the exercise).

## Example 4. A learning rate that explodes

```python
import numpy as np
x = np.array([1.0, 2.0, 3.0, 4.0]); y = 2 * x + 1
for lr in (0.01, 0.1, 0.5):
    w = b = 0.0
    for _ in range(50):
        err = w * x + b - y
        w -= lr * 2 * (err @ x) / 4
        b -= lr * 2 * err.mean()
    print(lr, round(w, 3), round(b, 3))
```

It prints:

```text
0.01 2.084 0.753
0.1 2.021 0.937
0.5 -4.334762691447147e+43 -1.474347925035429e+43
```

Run it. With `lr = 0.01` the answer is close but not converged; with `0.1` it is close; with `0.5` the numbers explode. Scale the inputs first and the same rate becomes safe: that is the reason the project makes you standardise.

## Example 5. Example 2, checked in code

The gradient of example 2, worked out by hand, next to a numerical estimate from two nearby points for each coordinate. A second, buggy formula forgets the `+ 3`, and the check points at the coordinate that is wrong.

```python
import numpy as np


def f(x):
    return x[0] ** 2 + 3 * x[0] + x[1] ** 2


def by_hand(x):
    return np.array([2 * x[0] + 3, 2 * x[1]])


def buggy(x):
    return np.array([2 * x[0], 2 * x[1]])


def numeric(f, x, eps=1e-5):
    g = np.zeros_like(x)
    for i in range(len(x)):
        step = np.zeros_like(x)
        step[i] = eps
        g[i] = (f(x + step) - f(x - step)) / (2 * eps)
    return g


x = np.array([1.0, -2.0])
print("numeric :", np.round(numeric(f, x), 6))
print("by hand :", by_hand(x), " agrees:", bool(np.max(np.abs(by_hand(x) - numeric(f, x))) < 1e-6))
print("buggy   :", buggy(x), " gap per coordinate", np.round(np.abs(buggy(x) - numeric(f, x)), 6))
```

It prints:

```text
numeric : [ 5. -4.]
by hand : [ 5. -4.]  agrees: True
buggy   : [ 2. -4.]  gap per coordinate [3. 0.]
```

The correct formula agrees to better than a millionth. The buggy one is off by exactly 3 in the first coordinate and by nothing in the second, so you know where to look.

**Scenario.** In Phase 2 you write the backward pass of a layer by hand. *What if* you skip this check? A wrong gradient does not crash anything: training still runs, the loss falls a little, and you spend days tuning a model whose learning rule is broken.

## Example 6. Bayes' rule, one piece of evidence at a time

Example 3's fraud filter, in code. The first flag lifts the probability from 0.5 % to about 31 %. A second, independent check that also flags lifts it much further, and a check that does **not** flag pulls it back down.

```python
def update(prior, flagged, sensitivity=0.9, false_alarm=0.01):
    if flagged:
        yes, no = sensitivity, false_alarm
    else:
        yes, no = 1 - sensitivity, 1 - false_alarm
    return prior * yes / (prior * yes + (1 - prior) * no)


p = 0.005
print(f"before any check: {p:.4f}")
for result in (True, True, False):
    p = update(p, result)
    print(f"after {'a flag' if result else 'no flag'}: {p:.4f}")
print("people out of 100,000:", round(100_000 * 0.005 * 0.9), "frauds flagged,",
      round(100_000 * 0.995 * 0.01), "honest flagged")
```

It prints:

```text
before any check: 0.0050
after a flag: 0.3114
after a flag: 0.9760
after no flag: 0.8044
people out of 100,000: 450 frauds flagged, 995 honest flagged
```

Each update uses the last answer as the new prior. That is all "updating a belief" means. The last line is example 3's table: 450 true alarms against 995 false ones.

**Scenario.** The bank sends an SMS when the first check flags, and freezes the card only after a second independent flag. *What if* the two checks are not independent, for example two models trained on the same data? Then the second flag adds much less than this calculation says, because it mostly repeats the first.

## Example 7. Maximum likelihood, by trying every answer

A shop's card machine approved 7 of the last 10 payments. What approval rate makes that record most probable? Try every rate from 0 to 1 in small steps, compute the log-likelihood of exactly this record, and take the best.

```python
import numpy as np

record = np.array([1, 1, 0, 1, 1, 1, 0, 1, 0, 1])    # 1 approved, 0 declined
rates = np.linspace(0.01, 0.99, 99)

k, n = record.sum(), len(record)
log_lik = k * np.log(rates) + (n - k) * np.log(1 - rates)
best = rates[np.argmax(log_lik)]
print("approved:", int(k), "of", n)
print("most likely rate:", round(float(best), 2))
print("log-likelihood at 0.5 and at the best:", round(float(log_lik[49]), 3), round(float(log_lik.max()), 3))
```

It prints:

```text
approved: 7 of 10
most likely rate: 0.7
log-likelihood at 0.5 and at the best: -6.931 -6.109
```

The search lands on 0.7, the fraction of approvals, which is what the formula of lesson 3 says. The formula is quicker, but the search shows what "maximum likelihood" means: the rate under which your data looks least surprising.

**Scenario.** The machine's supplier claims a 95 % approval rate. *What if* you compare the log-likelihood of 0.95 with that of 0.7 for this record? 0.95 makes three declines in ten very surprising. Ten payments are not much evidence, but they are a reason to watch the next hundred.

## Example 8. Standardise first, and the same step is safe

Distances from 1 to 40 km make the slope's gradient about 40 times larger than the intercept's. A learning rate that suits one is far too big for the other. Scale `x` to mean 0 and spread 1, fit there, and turn the answer back into naira per km.

```python
import numpy as np

km = np.array([1.0, 4.0, 9.0, 15.0, 22.0, 30.0, 40.0])
cost = 150 * km + 800                      # synthetic, no noise


def fit(x, y, lr, steps=500):
    w = b = 0.0
    with np.errstate(over="ignore", invalid="ignore"):
        for _ in range(steps):
            err = w * x + b - y
            w, b = w - lr * 2 * np.mean(err * x), b - lr * 2 * np.mean(err)
    return w, b


print("raw km, lr 0.1:", [float(v) for v in fit(km, cost, 0.1)])
mu, sd = km.mean(), km.std()
w_s, b_s = fit((km - mu) / sd, cost, 0.1)
w, b = w_s / sd, b_s - w_s * mu / sd       # back to the original units
print("scaled, lr 0.1:", round(float(w), 2), "naira per km,", round(float(b), 2), "naira to dispatch")
```

It prints:

```text
raw km, lr 0.1: [nan, nan]
scaled, lr 0.1: 150.0 naira per km, 800.0 naira to dispatch
```

On raw kilometres every step overshoots further, and after about 150 steps the numbers overflow to `nan`. On scaled ones the same rate finds 150 and 800, to two decimals. The last line of the fit is the project's "return parameters for the original units".

**Scenario.** Next month the courier adds interstate trips of 400 km. *What if* the model was tuned on raw kilometres with a rate that just worked? The new, larger distances make the old rate explode. With scaling inside the fit, the rate stays safe, whatever the units.
