---
id: c04
title: "Error analysis: finding where the model fails"
minutes: 60
---

## In plain words

A school with a good average exam score can still have one class where most pupils fail. The head teacher only finds it by looking class by class, and then by reading the failed scripts to see what went wrong. Error analysis is that habit for models: split the results into groups, find where the mistakes pile up, and read real wrong answers. The one thing to remember: the average hides the problem; the slices and the actual mistakes show you what to fix.

## Concept

A single score averages over every kind of row, and averages hide failures. **Error analysis** is the habit of taking the model's mistakes apart: who is it wrong for, in what situations, and why. It is the step that turns "accuracy 0.83" into a to-do list (collect more data here, fix this label problem, add this feature) and it is where fairness and safety problems are usually first noticed. This lesson gives you a short, repeatable procedure.

## Deep dive

**Slice the metric.** Group the test rows by something meaningful (region, device, customer segment, product category, tenure band, data source) and compute the metric inside each group *next to the group's row count*. Exercise E04 implements this slice report and a `worst_slice` helper that ignores groups too small to judge.

**Beware small slices.** A group of 10 rows with accuracy 0.4 might be bad luck. Give each slice an interval (lesson three) or require a minimum count before you act. Equally, do not conclude a gap of three points between groups of 400 is real: with a rate near 0.83 and 400 rows the interval is roughly plus or minus 4 points.

**Compare the share of errors with the share of rows.** If a group is 5% of the rows but 11% of the errors, it is failing at about twice the average rate. That ratio is a quick way to rank where to look first.

**Read the errors.** Sort the wrong predictions by how confident the model was and read the top 30 or so by hand. You are looking for patterns: wrong labels (the model is right and the label is wrong), ambiguous cases, a recurring data-entry quirk, a missing feature, a segment the training data barely covers. Write each pattern down as a named bucket with a count.

**Decide the fix by bucket.** Label noise needs relabelling rather than a better model. A thin segment needs more data or a segment-specific rule. A missing signal needs a feature. A distribution shift needs a fresh sample. Quantify each bucket's share of errors so you fix the largest first.

**Keep the analysis honest.** If you tune the model against the slices you inspected, those rows are no longer a clean test. Look at slices on a validation set while developing, and keep the final test set for the last check.

## Technical example

```python
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

rng = np.random.default_rng(5)
n = 6000
region = rng.choice(["north", "south", "east", "west"], n, p=[0.45, 0.30, 0.20, 0.05])
X = rng.normal(size=(n, 4))
signal = X[:, 0] + 0.8 * X[:, 1]
signal = np.where(region == "west", -signal, signal)         # the rule is reversed for the small region
y = ((signal + rng.normal(scale=0.7, size=n)) > 0).astype(int)
cols = np.column_stack([X, (region == "north"), (region == "south"), (region == "east"), (region == "west")]).astype(float)
tr, te = slice(0, 4000), slice(4000, n)
m = HistGradientBoostingClassifier(random_state=0).fit(cols[tr], y[tr])
pred = m.predict(cols[te])
yt, rt = y[te], region[te]
print("overall accuracy", round(float((pred == yt).mean()), 3))
for r in ("north", "south", "east", "west"):
    k = rt == r
    print(f"{r:<6} n={int(k.sum()):<4} accuracy {float((pred[k] == yt[k]).mean()):.3f}")
err = pred != yt
print("share of all errors from west:", round(float(err[rt == 'west'].sum() / err.sum()), 3),
      "(west is", round(float((rt == 'west').mean()), 3), "of rows)")
```

Running it prints:

```text
overall accuracy 0.828
north  n=916  accuracy 0.850
south  n=587  accuracy 0.838
east   n=388  accuracy 0.809
west   n=109  accuracy 0.642
share of all errors from west: 0.113 (west is 0.054 of rows)
```

The data is synthetic: the same rule predicts the label in every region except `west`, where the rule is reversed, and `west` is only about 5% of the rows. The overall accuracy of 0.828 looks fine. The slice table shows that `west` sits at 0.642 while the others range from 0.809 to 0.850. `west` makes up 5.4% of the test rows but 11.3% of the errors, about twice its share. The differences among `north`, `south` and `east` are small enough to be noise at these sizes (a rate near 0.83 on 388 rows has an interval of roughly plus or minus 4 points), so the table points at `west` and nowhere else. The fix is not a bigger model but more `west` data, or a rule that treats `west` separately, which is exactly what the model had too little evidence to learn.

## Real-life scenario

A lender's approval model has strong overall numbers. A regional manager notices complaints from one area, and an analyst slices the errors by region and finds that the area, with a small share of applications, has the lowest accuracy. Reading the top-confidence errors shows a bucket caused by a different income-documentation format used there. What if they had only looked at the aggregate score? The complaint would have been dismissed as anecdote. Instead the team adds a feature for the document type, collects more labelled examples from that region, and adds the slice to the monthly dashboard so a regression shows up early.

## Common mistakes

- Reporting only the overall metric.
- Acting on slices with a handful of rows.
- Slicing only by the features the model already uses, and missing slices like data source or time.
- Tuning against the test slices and then reporting them as clean.
- Blaming the model when the labels in the error bucket are wrong.

## Check yourself

1. A group is 3% of the rows and 9% of the errors. What does that say about its error rate relative to the average?
2. Why should every slice rate be printed with its row count?
3. What if the top 30 confident errors are mostly cases where the label looks wrong? What do you do next?
4. Which bucket would you fix first: 40% of errors from label noise, 35% from a thin segment, 25% from a missing feature? What else do you need to know?
