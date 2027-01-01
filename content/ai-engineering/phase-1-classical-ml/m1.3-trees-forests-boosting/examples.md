# Worked examples: Trees, forests and boosting

All data below is synthetic and generated with fixed seeds.

## Example 1. Depth is a leash

1,200 rows, a simple rule with an interaction, 12% of labels flipped. Test accuracy by tree depth: depth 1 gives 0.762, depth 2 gives 0.845, depth 4 gives 0.843, depth 8 gives 0.83 and an unrestricted tree with 131 leaves gives 0.787 (training accuracy 1.0).

**Scenario.** The unrestricted tree prints a beautiful, enormous rule list. *What if you present it to the business?* They act on rules that are noise. Depth 2 or 3 matches the real signal and fits on a slide.

## Example 2. One tree versus 200

Over 15 fresh datasets, a single unrestricted tree averages 0.776 test accuracy and a 200-tree forest 0.869. The out-of-bag score on one dataset was 0.874 against a test score of 0.887.

**Scenario.** A team wants a validation set but has only 800 labelled rows. *What if they use the OOB score?* They get a close estimate for free, but they still keep a final test set aside for the one number they will report.

## Example 3. The XOR blind spot

Four kinds of rows: (0,0) is class 0, (0,1) class 1, (1,0) class 1, (1,1) class 0. Every possible first question leaves both sides at 50/50, so a greedy tree sees zero gain and stops at the root.

**Scenario.** Two fraud signals ("new device" and "large amount") matter only when they differ in a specific way. *What if you assume trees find all interactions?* They find the ones with a visible first split. Add an engineered feature that combines the two columns, or check with a different model type.

## Example 4. Boosting runs past its best point

Boosted trees on 700 training rows with 15% label noise: best validation log loss 0.425 at round 22. At round 400 training loss is 0.06 and validation loss is 0.574.

**Scenario.** The training curve looks perfect. *What if you pick rounds by it?* You ship a model that is overconfident exactly where it is wrong. Early stopping on a validation set chooses the round for you.

## Example 5. The forest that cannot count past 20

Trained on `y = 2x` for x between 0 and 10, a forest predicts 19.78 at x = 20, where the truth is 40. A linear model's mean error outside the range is 0.05; the forest's is 10.22.

**Scenario.** Demand doubles after a new contract. *What if the model is a forest?* It predicts the old ceiling. Guard inputs against the training range and combine a trend with the tree model.

## Example 6. Importance that lies

A column of random IDs gets 33% of a forest's impurity importance. Permutation importance on held-out rows says the ID is worth about nothing (-0.013) and the real signal is worth 0.208.

**Scenario.** A report says "customer ID number is the third most important factor in churn". *What if nobody checks?* It becomes a slide. Always confirm importance on held-out data.

## Example 7. The split search, by hand

Twelve applicants, their missed payments and whether they defaulted. Try every midpoint between distinct values as a question "missed <= t?" and measure how much each one lowers Gini impurity.

```python
import numpy as np

missed = np.array([0, 0, 1, 0, 2, 3, 1, 4, 0, 2, 5, 1])   # missed payments
default = np.array([0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 1, 1])   # 1 = defaulted


def gini(y):
    if len(y) == 0:
        return 0.0
    p = np.array([np.sum(y == 0), np.sum(y == 1)]) / len(y)
    return 1 - np.sum(p ** 2)


values = np.unique(missed)
print(f"impurity before any question: {gini(default):.3f}")
for t in (values[:-1] + values[1:]) / 2:
    left, right = default[missed <= t], default[missed > t]
    after = (len(left) * gini(left) + len(right) * gini(right)) / len(default)
    print(f"missed <= {t}: left {len(left):>2} rows, right {len(right):>2}, gain {gini(default) - after:.3f}")
```

It prints:

```text
impurity before any question: 0.486
missed <= 0.5: left  4 rows, right  8, gain 0.174
missed <= 1.5: left  7 rows, right  5, gain 0.210
missed <= 2.5: left  9 rows, right  3, gain 0.227
missed <= 3.5: left 10 rows, right  2, gain 0.136
missed <= 4.5: left 11 rows, right  1, gain 0.062
```

**Scenario.** The best question is "missed <= 2.5", with a gain of 0.227. Notice that "missed <= 0.5" makes a very pure left side (four non-defaulters) but leaves a mixed right side, so its gain is smaller. The gain weighs both sides by their size. This is exactly what exercise E01 computes. *What if* one applicant with 2 missed payments had defaulted? The counts on each side change, and so can the winner. Small tables give jumpy trees, which is lesson 2's reason for forests.

## Example 8. The XOR blind spot, in numbers

100 transactions and two signals, `new_device` and `big_amount`. Fraud happens when exactly one of the two is on. A tree's first question can use only one signal.

```python
import numpy as np

new_device = np.array([0, 0, 1, 1] * 25)
big_amount = np.array([0, 1, 0, 1] * 25)
fraud = new_device ^ big_amount                   # fraud only when exactly one signal is on


def gain(x, y):
    def gini(v):
        p = v.mean()
        return 2 * p * (1 - p)
    left, right = y[x == 0], y[x == 1]
    return gini(y) - (len(left) * gini(left) + len(right) * gini(right)) / len(y)


print(f"split on new_device:      gain {gain(new_device, fraud):.3f}")
print(f"split on big_amount:      gain {gain(big_amount, fraud):.3f}")
differ = (new_device != big_amount).astype(int)   # an engineered feature
print(f"split on 'signals differ': gain {gain(differ, fraud):.3f}")
```

It prints:

```text
split on new_device:      gain 0.000
split on big_amount:      gain 0.000
split on 'signals differ': gain 0.500
```

**Scenario.** Both single questions have a gain of exactly zero: each side stays half fraud, half not. A greedy tree sees no reason to split and stops at the root. One engineered column that says "the two signals differ" makes the problem perfectly solvable in one question. *What if* the data had a little noise, so one split had a tiny gain by chance? The tree would split on it and might then find the pattern on the second level. Trees can stumble onto interactions, but you cannot count on it.

## Example 9. Why about a third of the rows are out of bag

Draw n row numbers with replacement, as bagging does, and count the share of rows that were never drawn. Repeat for 50 seeds and for four sizes of data.

```python
import numpy as np

for n in (10, 100, 1000, 10000):
    shares = []
    for seed in range(50):
        drawn = np.random.default_rng(seed).integers(0, n, n)
        shares.append(1 - len(np.unique(drawn)) / n)   # rows never drawn: out-of-bag
    print(f"n={n:>5}: out-of-bag share {np.mean(shares):.3f}   (1 - 1/n)^n = {(1 - 1 / n) ** n:.3f}")
```

It prints:

```text
n=   10: out-of-bag share 0.348   (1 - 1/n)^n = 0.349
n=  100: out-of-bag share 0.369   (1 - 1/n)^n = 0.366
n= 1000: out-of-bag share 0.368   (1 - 1/n)^n = 0.368
n=10000: out-of-bag share 0.368   (1 - 1/n)^n = 0.368
```

**Scenario.** The share settles at 0.368, which is `(1 - 1/n)^n` and, for large n, `1/e`. So every tree in a forest leaves about 37% of the rows unseen, and those rows score it honestly. That is the out-of-bag estimate from lesson 2 and exercise E03. *What if* you draw only half as many rows as n (a smaller bootstrap)? Far more rows stay out of bag, each tree is weaker and the trees differ more. Some libraries offer this as `max_samples`; it is a trade between speed, variety and strength.

## Example 10. Boosting stumps: learning rate and the wall at the edge

200 synthetic points on a straight trend `y = 2x`, with x between 0 and 10. Boost regression stumps for 100 rounds with learning rate 1.0 and 0.1, and also ask each model for x = 20.

```python
import numpy as np

rng = np.random.default_rng(4)
x = rng.uniform(0, 10, 200)
y = 2 * x + rng.normal(0, 2, 200)                 # a straight trend with noise
xv = rng.uniform(0, 10, 200)
yv = 2 * xv + rng.normal(0, 2, 200)


def stump(x, r):
    order = np.argsort(x)
    xs, rs = x[order], r[order]
    best = None
    for i in range(1, len(xs)):
        left, right = rs[:i], rs[i:]
        sse = np.sum((left - left.mean()) ** 2) + np.sum((right - right.mean()) ** 2)
        if best is None or sse < best[0]:
            best = (sse, (xs[i - 1] + xs[i]) / 2, left.mean(), right.mean())
    return best[1:]


for lr in (1.0, 0.1):
    pred, pv, p20, stumps = np.full(200, y.mean()), np.full(200, y.mean()), y.mean(), []
    for rnd in range(1, 101):
        t, a, b = stump(x, y - pred)
        pred += lr * np.where(x <= t, a, b)
        pv += lr * np.where(xv <= t, a, b)
        p20 += lr * (a if 20 <= t else b)
        if rnd in (1, 10, 100):
            print(f"lr {lr}, round {rnd:>3}: train MSE {np.mean((y - pred) ** 2):6.2f}  "
                  f"validation MSE {np.mean((yv - pv) ** 2):6.2f}")
    print(f"lr {lr}: prediction at x = 20 is {p20:.1f} (a straight line says 40)")
```

It prints:

```text
lr 1.0, round   1: train MSE  13.39  validation MSE  11.51
lr 1.0, round  10: train MSE   4.27  validation MSE   5.38
lr 1.0, round 100: train MSE   2.83  validation MSE   5.12
lr 1.0: prediction at x = 20 is 19.6 (a straight line says 40)
lr 0.1, round   1: train MSE  34.33  validation MSE  33.82
lr 0.1, round  10: train MSE  13.44  validation MSE  12.83
lr 0.1, round 100: train MSE   3.24  validation MSE   4.41
lr 0.1: prediction at x = 20 is 19.1 (a straight line says 40)
```

**Scenario.** With `lr 1.0` the training error falls fast and keeps falling, while the validation error stops at about 5: the later stumps fit noise. With `lr 0.1` progress is slower, and after 100 rounds the validation error is lower. Both models answer about 19 at x = 20. A stump can only return averages of training targets, so no sum of stumps goes past the highest value it has seen. *What if* next year's orders are all above x = 10? Every prediction is stuck near the old maximum. Check new inputs against the training range, and model a trend separately if the future may leave it.
