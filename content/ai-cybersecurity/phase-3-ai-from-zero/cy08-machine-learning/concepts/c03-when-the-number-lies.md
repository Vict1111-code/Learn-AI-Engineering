---
id: c03
title: When the number lies, honest measurement and the base-rate trap
minutes: 60
---

## Concept

Ask a new model "how good are you?" and the tempting answer is **accuracy**: the fraction of predictions it got right. For most security problems, accuracy is close to worthless, and believing it is dangerous. The reason is that the thing you are looking for is **rare**. If one login in a thousand is an attack, a model that says "normal" every single time is 99.9% accurate and catches zero attacks. The number is high and the model is useless.

So you need measures that look at the rare class on purpose. They come from four counts, and once you have those four counts you can say something true about the model instead of something flattering.

## Deep dive

Sort every prediction into a **confusion matrix** of four boxes, for a "positive" class (say, attack):

- **True positive (TP):** it was an attack, and you flagged it.
- **False positive (FP):** it was normal, but you flagged it. A false alarm.
- **False negative (FN):** it was an attack, and you missed it.
- **True negative (TN):** it was normal, and you let it pass.

From these:

- **Precision** = TP / (TP + FP). Of the things you flagged, how many were real? Low precision means you cry wolf, and people stop listening.
- **Recall** (also called the true-positive rate) = TP / (TP + FN). Of the real attacks, how many did you catch? Low recall means attacks walk past.
- **F1** = the harmonic mean of precision and recall, one number that is only high when *both* are high.

Precision and recall pull against each other. Flag more things and you catch more attacks (recall up) but raise more false alarms (precision down). Where you sit on that trade-off is a decision about costs, not a fact about the model.

**The base-rate trap.** This is the one that fools smart people. Suppose attacks are 1 in 1,000, and your detector is excellent: it catches 99% of attacks (recall 0.99) and only false-alarms on 1% of normal traffic. Out of a million events there are about 1,000 attacks; you catch 990. But 1% of the 999,000 normal events is about 9,990 false alarms. So of roughly 10,980 alerts, only 990 are real: your precision is about 9%. More than nine in ten alerts are noise, from a detector that sounded superb. When the base rate is tiny, even a small false-positive rate buries the true positives. You cannot reason about a detector without knowing how rare the thing is.

## Technical example

Compute the four counts and the two measures from plain prediction arrays, then watch the base-rate trap appear. Numbers are rounded so the output is exact.

```python
import numpy as np

def scores(y_true, y_pred):
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return tp, fp, precision, recall

# 1,000 attacks and 999,000 normal. Build predictions to an exact recall and
# false-positive rate, so there is no randomness to argue with.
attacks, normal = 1000, 999000
tp_count, fp_count = 990, 9990                 # catch 99% of attacks; false-alarm on 1% of normal
y_true = np.array([1] * attacks + [0] * normal)
y_pred = np.array([1] * tp_count + [0] * (attacks - tp_count)     # the attacks
                  + [1] * fp_count + [0] * (normal - fp_count))    # the normal traffic
tp, fp, precision, recall = scores(y_true, y_pred)
print("caught attacks (TP):", tp)
print("false alarms (FP):", fp)
print("recall:", round(recall, 2))
print("precision:", round(precision, 2))
```

It prints:

```text
caught attacks (TP): 990
false alarms (FP): 9990
recall: 0.99
precision: 0.09
```

Recall 0.99 looks like a triumph; precision 0.09 is the truth an analyst lives with: ten alerts to read for every real one. Exercise E05 makes you compute this from the rates alone, before you trust any detector.

## Real-life scenario

A vendor sells an intrusion detector advertised as "99.9% accurate". A security team almost buys it, then asks the question this lesson teaches: what is the base rate, and what is the precision at that rate? It turns out attacks are about 1 in 50,000 on their network, and at the vendor's false-positive rate the team would face thousands of false alarms a day. The analysts would drown, miss the real alert in the pile, and the expensive tool would make them *less* safe.

*What if the team had only looked at accuracy?* They would have bought it, and learned the truth the hard way, as alert fatigue, the state where people click "dismiss" without reading because almost everything is noise.

*What if they tuned the detector for higher precision?* Fewer alerts, each more likely real, but now it misses some attacks (recall drops). That trade is theirs to make with eyes open, which is the whole point: the model gives counts, humans choose the balance.

## Common mistakes

- Judging a rare-event detector by accuracy.
- Reporting recall without precision, or the other way round, hiding half the story.
- Ignoring the base rate, so a "1% false-positive rate" sounds harmless when it is not.
- Picking a threshold once and never revisiting it as traffic changes.
- Treating the precision-recall balance as the model's property rather than a cost decision.

## Check yourself

1. Why is accuracy a poor measure when attacks are rare? Give the "always say normal" example.
2. Define precision and recall in one sentence each, in terms of TP, FP, FN.
3. Attacks are 1 in 1,000; recall 0.99; false-positive rate 1%. Roughly what is precision, and why so low?
4. What is alert fatigue, and which measure warns you of it?
5. Who should choose where to sit on the precision-recall trade-off, and why?

## Sources

Composed from Google's Machine Learning Crash Course (classification metrics), and the standard definitions of the confusion matrix, precision, recall and F1.
