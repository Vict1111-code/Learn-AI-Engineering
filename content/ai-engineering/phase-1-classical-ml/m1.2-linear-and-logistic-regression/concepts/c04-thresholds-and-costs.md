---
id: c04
title: "From probability to decision: thresholds and costs"
minutes: 50
---

## In plain words

A security guard at a bank decides who to stop for a bag check. Stopping an honest customer wastes a minute; missing a thief loses a lot of money. So the guard stops people even when they are only a little suspicious. A model's probability is the suspicion, and the threshold is the point where the guard acts. The one thing to remember: set the threshold from what each kind of mistake costs, not from the habit of 0.5.

## Concept

A classifier gives a probability. A business needs an action: approve or decline, call or ignore, flag or pass. The step between them is a **threshold**: act when the probability is at least `t`. The default `t = 0.5` is correct only when both kinds of mistake cost the same and the classes are balanced, which is almost never true. Choosing `t` from the real costs of **false positives** (acting when you should not have) and **false negatives** (missing a real case) is one of the highest-value decisions in an applied project.

## Deep dive

**The four outcomes.** For each row the model's decision is a true positive, true negative, false positive or false negative. Count them on held-out data. Module 1.4 develops precision, recall and ROC curves; here we use the simplest tool: total cost.

**Cost-based threshold.** Assign a cost to each mistake, for example declining a good applicant (false positive) costs 1 unit of lost margin, approving one who defaults (false negative) costs 10. For each candidate threshold compute `FP * 1 + FN * 10` and pick the threshold with the lowest total. Exercise E04 implements exactly this. As the cost of misses rises, the best threshold falls: you accept more false alarms to catch more real cases.

**Accuracy can point the wrong way.** On data with 17% positives, the model at `t = 0.5` has the highest accuracy and the highest cost. A lower threshold sacrifices accuracy for a much better business outcome. Judging by accuracy alone chooses the wrong threshold.

**Thresholds are tuned on validation data.** Choose `t` on a validation set or by cross-validation. Then report the cost on the untouched test set. Tuning `t` on the test set is leakage.

**Calibration.** The threshold logic assumes the probabilities mean what they say: of the rows scored 0.2, about 20% should be positive. Logistic regression is usually reasonably calibrated; many other models are not. Check with a table of predicted versus observed rates in probability bins (Module 1.4).

**Class weights and resampling.** You can also change training by weighting positives more (`class_weight`), which shifts probabilities upward. This changes calibration, so thresholds must be re-chosen afterwards. For a first pass, keep the model plain and move the threshold.

**Capacity constraints.** Often the real rule is "we can call 200 customers a day". Then the threshold is whichever probability cuts the list at 200, and cost still decides whether the list is worth calling at all.

**Report the operating point.** State the threshold, the counts of the four outcomes, the cost and the baseline cost ("approve everyone", "decline everyone").

## Technical example

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(1)
N = 5000
X = rng.normal(size=(N, 3))
z = 1.3*X[:, 0] - 0.9*X[:, 1] + 0.5*X[:, 2] - 2.2
y = (rng.random(N) < 1/(1 + np.exp(-z))).astype(int)
m = LogisticRegression().fit(X[:3500], y[:3500])
p, yt = m.predict_proba(X[3500:])[:, 1], y[3500:]
for t in (0.5, 0.2, 0.1, 0.05):
    pred = p >= t
    fp = int(((pred == 1) & (yt == 0)).sum()); fn = int(((pred == 0) & (yt == 1)).sum())
    print(t, fp, fn, fp + 10*fn, round(float((pred == yt).mean()), 3))
# 0.5   39 165 1689 0.864
# 0.2  266  68  946 0.777
# 0.1  532  24  772 0.629
# 0.05 782   9  872 0.473
```

The columns are threshold, false positives, false negatives, total cost and accuracy. On the 1,500 held-out rows (255 of them positive, so doing nothing scores 0.83), `t = 0.5` has the best accuracy (0.864) and the worst cost (1,689). The threshold `0.1` has the lowest cost (772) while its accuracy (0.629) is far *below* the do-nothing baseline. For this business, the lower-accuracy operating point is the better one.

## Real-life scenario

A lender's analyst ships the model at the default threshold. Each missed defaulter costs about ten times a declined good customer in margin, but the system has been optimised for accuracy. The monthly loss report shows steady write-offs. What if the analyst had asked finance for the cost ratio before choosing `t`? A threshold near 0.1 would have caught about 231 of the 255 defaulters instead of 90, at the price of declining 532 good applicants instead of 39, and the net effect in the example above is a cost drop of about 54%. Whether the lender wants that trade also depends on the customers they lose, which is why the costs belong in the conversation with the business.

## Common mistakes

- Using 0.5 by default without thinking.
- Optimising accuracy on imbalanced data.
- Choosing the threshold on the test set.
- Changing class weights and forgetting to re-pick the threshold.
- Not reporting the cost of the trivial strategies.

## Check yourself

1. If a false negative costs 5 and a false positive costs 1, which direction should the threshold move from 0.5, and why?
2. What if the best threshold is "flag nobody"? What does that say about the model or the costs?
3. Why must the probabilities be calibrated for a cost-based threshold to be trusted?
4. How would a capacity of 200 calls a day change how you pick the threshold?
