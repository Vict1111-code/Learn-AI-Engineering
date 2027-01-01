---
id: c03
title: How sure are you? Intervals and fair comparisons
minutes: 60
---

## In plain words

If you taste one spoon of a big pot of jollof, you get an idea of the pot; if you taste ten spoons, you are far more sure. A test score from a small test set is one spoon. The bootstrap is a way to ask "how different could this score have been if I had tasted other spoons?" and gives a range instead of one number. When you compare two pots, taste them from the same spoonfuls of rice. The one thing to remember: every score comes with a range, and two models should be compared on the same rows.

## Concept

Every evaluation number comes from a finite test set, so it is an *estimate* with noise around it. A test accuracy of 0.84 on 100 rows and 0.84 on 20,000 rows are very different pieces of evidence. This lesson teaches you to attach an **uncertainty interval** to a metric with the **bootstrap**, to compare two models on the same rows with a **paired** comparison, and to decide when a difference is real enough to act on.

## Deep dive

**Where the noise comes from.** Resampling the test set would give a slightly different score each time. The more rows you have, the smaller that wobble: the width of an interval shrinks with the square root of the sample size, so four times the data halves the width. There is a second source of noise that a test-set interval does *not* capture: training randomness (a different seed or training sample gives a different model). Cross-validation folds (Module 1.1) and repeated seeds cover that part.

**The percentile bootstrap.** Draw `n` row indices *with replacement* from the test set, compute the metric on that resample, and repeat a thousand or more times. The middle 95% of those values (the 2.5th and 97.5th percentiles) is an approximate 95% interval. It works for almost any metric (accuracy, F1, AUC, MAE) with no formula. You implement it in Exercise E04.

**Compare models on the same rows.** If model A and model B are scored on the same test rows, their errors are correlated: most rows are easy for both. The honest question is "on the rows where they *disagree*, who wins more?", and a **paired bootstrap** answers it. Resample row indices once, compute the *difference* in the metric on that resample, repeat, and look at the interval of differences. If it excludes 0, the gap is unlikely to be noise from this test set. Comparing two separate intervals ("do they overlap?") throws away the pairing and is too cautious.

**Practical significance.** A difference can be statistically clear and still too small to matter. Always read the interval against a cost: "+4 points, interval 1.8 to 7.4" is a statement you can price.

**Splits that fit the data.** Everything above assumes rows are independent. If one customer appears many times, or the future is predicted from the past, resample or split by *group* or by *time* instead of by row, otherwise the interval is too narrow and the score too optimistic (Module 1.1).

**Report the count.** Always put `n` beside a rate, and the number of positives beside a recall.

## Technical example

```python
import numpy as np

def boot_ci(correct, n_boot=2000, seed=0):
    r = np.random.default_rng(seed)
    n = len(correct)
    vals = [correct[r.integers(0, n, n)].mean() for _ in range(n_boot)]
    return np.percentile(vals, [2.5, 97.5])

# The same model, true accuracy 0.84, scored on test sets of different sizes.
rng = np.random.default_rng(7)
for n in (100, 400, 2000):
    c = (rng.random(n) < 0.84).astype(float)
    lo, hi = boot_ci(c)
    print(f"n={n:<5} accuracy {c.mean():.3f}  95% interval [{lo:.3f}, {hi:.3f}]  width {hi - lo:.3f}")

# Two models scored on the SAME 500 rows. B keeps almost all of A's wins and fixes some of A's losses.
r = np.random.default_rng(4)
n = 500
a_ok = r.random(n) < 0.80
u = r.random(n)
b_ok = np.where(a_ok, u > 0.03, u < 0.30)
print("A", a_ok.mean().round(3), "B", b_ok.mean().round(3))
print("A interval", boot_ci(a_ok.astype(float)).round(3), "B interval", boot_ci(b_ok.astype(float)).round(3))

q = np.random.default_rng(1)
diffs = []
for _ in range(3000):
    i = q.integers(0, n, n)                 # the SAME resampled rows for both models
    diffs.append(b_ok[i].mean() - a_ok[i].mean())
print("paired difference interval", np.percentile(diffs, [2.5, 97.5]).round(3))
```

Running it prints:

```text
n=100   accuracy 0.830  95% interval [0.760, 0.900]  width 0.140
n=400   accuracy 0.843  95% interval [0.807, 0.877]  width 0.070
n=2000  accuracy 0.839  95% interval [0.821, 0.855]  width 0.034
A 0.762 B 0.808
A interval [0.722 0.796] B interval [0.77 0.84]
paired difference interval [0.018 0.074]
```

In the first loop the model's true accuracy is 0.84 every time, but the test sets give 0.830, 0.843 and 0.839, and the intervals are 14, 7 and 3.4 points wide. Going from 100 to 400 rows halves the width exactly as the square-root rule predicts, and with 100 rows an honest reading of "0.83" is "somewhere between 0.76 and 0.90". In the second part, model B scores 0.808 and model A 0.762 on the same 500 rows. The two separate intervals, [0.722, 0.796] and [0.77, 0.84], overlap, so a quick glance says "no clear winner". The paired interval for the *difference* is [0.018, 0.074], entirely above zero, because B keeps nearly all of A's correct answers and fixes some of A's mistakes. The pairing is what makes the evidence strong.

## Real-life scenario

A product team has a new model that scores 4.6 points better on last month's 500-row evaluation set, and the launch review splits: the sceptic says the intervals overlap, so ship nothing; the enthusiast says 4.6 points is 4.6 points. What if they run the paired bootstrap? The interval for the gain is 1.8 to 7.4 points, so the gain is real but its size is uncertain. They ship with a plan to measure again after the launch on a larger sample, and they write the interval, not just the point estimate, in the launch note.

## Common mistakes

- Reporting a test score without its sample size or an interval.
- Declaring a winner from a one-point gap on a few hundred rows.
- Comparing two models by whether separate intervals overlap instead of pairing them.
- Bootstrapping rows when the data has groups or time order.
- Treating the interval as covering training randomness; it only covers test-set sampling.

## Check yourself

1. Why did the interval width halve from 100 to 400 rows rather than shrink by four?
2. Why can a paired interval exclude zero even when the two separate intervals overlap?
3. What if the same customer appears 20 times in the test set? What happens to the interval's honesty?
4. A gain is 3 points with interval 0.5 to 5.5. What would you want to know before deciding to ship?
