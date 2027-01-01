# Worked examples: Evaluation and error analysis

All data below is synthetic and generated with fixed seeds. Every number is the output of the matching lesson snippet.

## Example 1. The 95% accurate model that finds nothing

Test set: 8,000 rows, 416 of them positive (5.2%). Predicting "never flag" gives accuracy 0.948, precision 0 and recall 0. A real model at threshold 0.5 scores accuracy 0.952, precision 0.647 and recall 0.180.

**Scenario.** A fraud lead hears "95% accurate" and approves the launch. *What if the team had also reported recall?* The lead would have seen that 82% of fraud passes through at the default threshold, and asked for a lower one.

## Example 2. One model, four thresholds

Same model, same data. Threshold 0.5 gives F1 0.282; threshold 0.2 gives precision 0.358, recall 0.502 and F1 0.418; threshold 0.1 gives recall 0.683 but precision 0.241 and F1 0.356. ROC AUC is 0.88 and average precision is 0.392 whatever threshold you pick.

**Scenario.** Operations can review 100 alerts a day. *What if you set the threshold from the model's F1 alone?* You might produce 400 alerts. Choose the threshold from the review capacity and the cost of a miss, then report the precision and recall you get there.

## Example 3. Same AUC, very different probabilities

Three models score ROC AUC 0.808, 0.817 and 0.821. Their Brier scores are 0.219, 0.175 and 0.173, and their expected calibration errors 0.184, 0.023 and 0.009. The raw boosted model gave scores of 0.9 or higher to 2,154 of 6,000 rows (mean score 0.984), but only 79.3% of those were positive.

**Scenario.** A lender prices loans from the probability. *What if it ships the raw boosted model because "AUC is fine"?* It sells its cheapest rate to applicants who default about one time in five, not the roughly one in sixty the score implies.

## Example 4. How wide is "0.84"?

A model with true accuracy 0.84 scored on 100, 400 and 2,000 rows gave 0.830, 0.843 and 0.839, with 95% interval widths of 0.140, 0.070 and 0.034.

**Scenario.** A teammate says "we hit 0.83 on the pilot data" (100 rows). *What if you plan the launch around that number?* The honest range is 0.76 to 0.90, which includes results that would fail your target and results that would beat it.

## Example 5. Overlapping intervals, clear winner

Model A scores 0.762 and model B 0.808 on the same 500 rows. Separate intervals: A [0.722, 0.796], B [0.77, 0.84], which overlap. The paired interval for the difference is [0.018, 0.074].

**Scenario.** A review meeting stalls because "the intervals overlap". *What if the team compares the models row by row instead?* B wins consistently on the rows where the two disagree, so the gain is real. The size is still uncertain, so the team writes down the interval, not the point estimate.

## Example 6. The region that hides in the average

Overall accuracy 0.828. By region: north 0.850 (916 rows), south 0.838 (587), east 0.809 (388), west 0.642 (109). West is 5.4% of the rows and 11.3% of the errors.

**Scenario.** Complaints arrive from the west region and the dashboard shows 0.828. *What if nobody slices the metric?* The complaints are dismissed as anecdotes while a real, fixable problem (too little west data to learn a reversed rule) continues.

## Example 7. One model, four ways to report it

5,000 synthetic card payments, 5% fraud, and a model's scores. Compare "never flag" with three thresholds on accuracy, precision, recall and F1.

```python
import numpy as np

rng = np.random.default_rng(8)
n = 5000
y = rng.random(n) < 0.05                          # 5% fraud (synthetic)
score = np.clip(rng.normal(0.15 + 0.35 * y, 0.15), 0, 1)


def row(name, flag):
    tp, fp, fn = np.sum(flag & y), np.sum(flag & ~y), np.sum(~flag & y)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn)
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    print(f"{name:<14} flags {flag.sum():>4}  accuracy {np.mean(flag == y):.3f}  "
          f"precision {prec:.3f}  recall {rec:.3f}  F1 {f1:.3f}")


row("never flag", np.zeros(n, dtype=bool))
for t in (0.6, 0.45, 0.3):
    row(f"score >= {t}", score >= t)
```

It prints:

```text
never flag     flags    0  accuracy 0.957  precision 0.000  recall 0.000  F1 0.000
score >= 0.6   flags   54  accuracy 0.966  precision 0.926  recall 0.233  F1 0.372
score >= 0.45  flags  228  accuracy 0.966  precision 0.601  recall 0.637  F1 0.619
score >= 0.3   flags  907  accuracy 0.853  precision 0.214  recall 0.902  F1 0.346
```

**Scenario.** "Never flag" scores 0.957 accuracy and catches nothing. At 0.6 the flags are almost always right (precision 0.926) but three quarters of the fraud passes. At 0.3 the model finds 90% of the fraud, but four out of five flags are false alarms. Accuracy barely tells these apart; precision and recall do. *What if* the fraud team can check 250 payments a day? Then 0.45 fits the capacity and gives the best F1 here. Choose from capacity and cost, then report the precision and recall you get there.

## Example 8. ROC AUC from ranks, and the rarity that AUC hides

4,000 rows with about 3% positives. Compute ROC AUC from ranks, as in exercise E02, and average precision as the mean precision at the rank of each real positive.

```python
import numpy as np

rng = np.random.default_rng(9)
n = 4000
y = (rng.random(n) < 0.03).astype(int)           # 3% positives
s = rng.normal(0, 1, n) + 1.8 * y                # model scores

# ROC AUC from ranks (no ties here)
ranks = np.empty(n)
ranks[np.argsort(s)] = np.arange(1, n + 1)
pos, neg = y.sum(), n - y.sum()
auc = (ranks[y == 1].sum() - pos * (pos + 1) / 2) / (pos * neg)

# Average precision: mean precision at the rank of each real positive
order = np.argsort(-s)
hits = np.cumsum(y[order])
ap = np.mean((hits / np.arange(1, n + 1))[y[order] == 1])
print(f"positives {pos} of {n}, base rate {pos / n:.3f}")
print(f"ROC AUC {auc:.3f}   average precision {ap:.3f}")
print(f"top 100 by score: {hits[99]} real positives, precision {hits[99] / 100:.2f}")
```

It prints:

```text
positives 94 of 4000, base rate 0.024
ROC AUC 0.912   average precision 0.310
top 100 by score: 39 real positives, precision 0.39
```

**Scenario.** ROC AUC is 0.912, which sounds excellent. Average precision is 0.310, and among the top 100 scores only 39 are real. Both are true: the model ranks well, but positives are so rare that even a good ranking gives a list that is mostly wrong at the top. AP has a baseline equal to the base rate (0.024 here); ROC AUC's baseline is always 0.5. *What if* positives became even rarer, say 0.5%? ROC AUC would hardly move, while AP and the precision of the top 100 would fall. On rare problems, report AP or precision at the list size you will use.

## Example 9. A reliability table for an overconfident model

6,000 synthetic loans with known true default chances. An overconfident model reports the square root of each true chance: the order is the same, so ROC AUC is identical, but the numbers are too large.

```python
import numpy as np

rng = np.random.default_rng(10)
n = 6000
true_p = rng.uniform(0.02, 0.6, n)
y = rng.random(n) < true_p
said = true_p ** 0.5                              # an overconfident model: same order, bigger numbers


def table(p):
    bins = np.minimum((p * 5).astype(int), 4)     # five buckets of width 0.2
    ece = 0.0
    for b in range(5):
        m = bins == b
        if m.any():
            ece += m.mean() * abs(y[m].mean() - p[m].mean())
            print(f"  {b / 5:.1f}-{(b + 1) / 5:.1f}: said {p[m].mean():.2f}, happened {y[m].mean():.2f}, rows {m.sum()}")
    print(f"  Brier {np.mean((p - y) ** 2):.4f}  ECE {ece:.3f}")


print("overconfident model")
table(said)
print("the honest probabilities")
table(true_p)
```

It prints:

```text
overconfident model
  0.0-0.2: said 0.17, happened 0.02, rows 188
  0.2-0.4: said 0.31, happened 0.12, rows 1201
  0.4-0.6: said 0.51, happened 0.25, rows 2159
  0.6-0.8: said 0.69, happened 0.49, rows 2452
  Brier 0.2360  ECE 0.221
the honest probabilities
  0.0-0.2: said 0.11, happened 0.11, rows 1820
  0.2-0.4: said 0.30, happened 0.29, rows 2126
  0.4-0.6: said 0.50, happened 0.51, rows 2054
  Brier 0.1862  ECE 0.008
```

**Scenario.** In every bucket the overconfident model says more than what happens: it says 0.51 where a quarter default. Its Brier score and ECE are much worse. The honest probabilities sit on the diagonal (ECE 0.008). The ranking is the same in both cases; only calibration tells them apart. *What if* a lender sets prices from the overconfident numbers? Every applicant looks riskier than they are, and good customers are priced away. Isotonic or Platt calibration on validation data would map 0.51 back to about 0.25.

## Example 10. Overlapping intervals, a real difference

Two models on the same 500 test rows. Model B is model A with a few of its mistakes fixed. Bootstrap the rows 2,000 times, scoring both models on the same resampled rows each time.

```python
import numpy as np

rng = np.random.default_rng(12)
n = 500
y = rng.integers(0, 2, n)
a = np.where(rng.random(n) < 0.76, y, 1 - y)      # model A: right about 76% of the time
b = np.where(rng.random(n) < 0.85, a, y)          # model B fixes a few of A's mistakes
ok_a, ok_b = (a == y).astype(float), (b == y).astype(float)

boot = np.random.default_rng(0)
acc_a, acc_b, diff = [], [], []
for _ in range(2000):
    idx = boot.integers(0, n, n)                  # the SAME rows for both models
    acc_a.append(ok_a[idx].mean())
    acc_b.append(ok_b[idx].mean())
    diff.append(ok_b[idx].mean() - ok_a[idx].mean())
for name, point, vals in (("A", ok_a.mean(), acc_a), ("B", ok_b.mean(), acc_b), ("B - A", ok_b.mean() - ok_a.mean(), diff)):
    lo, hi = np.percentile(vals, [2.5, 97.5])
    print(f"{name:<6} {point:.3f}  95% interval [{lo:.3f}, {hi:.3f}]")
```

It prints:

```text
A      0.736  95% interval [0.698, 0.774]
B      0.752  95% interval [0.714, 0.788]
B - A  0.016  95% interval [0.006, 0.028]
```

**Scenario.** The separate intervals for A and B overlap a lot, so a quick reading says "no difference". The paired interval for B minus A is [0.006, 0.028]: it excludes zero, because on the rows where the models disagree, B is right far more often. Lesson 3 and exercise E07 use this paired bootstrap. *What if* the two models had been scored on different test sets? You could not pair the rows, and the extra noise from the different sets could hide a small real gain. Keep one test set for every model you compare.
