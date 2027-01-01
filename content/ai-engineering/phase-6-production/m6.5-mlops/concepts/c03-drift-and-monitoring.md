---
id: c03
title: Drift and monitoring models in production
minutes: 50
---

## In plain words

A fruit seller learns that most customers at the stall buy oranges. Then a school opens next door, and suddenly children want bananas. The stock is now wrong, even though nothing about oranges changed. Drift is this: the world your model sees slowly stops looking like the world it learned from. You notice it first by watching who comes to the stall, long before you count the unsold oranges at the end of the month. The thing to remember: watch the inputs now, and check the real results as soon as they arrive.

## Concept

A model learns the patterns in its training data. When the data it sees in production stops looking like that, its quality falls, often quietly. **Drift** is the general name for that change. Three kinds are worth telling apart:

- **Data drift (covariate shift)**: the inputs change. New products, a new country, a new form field, customers who write differently. The relation between input and correct answer may be the same, but the model meets inputs it never learned from.
- **Concept drift**: the correct answer for the same input changes. "Where is my order" used to mean delivery; after a company starts holding orders for fraud checks, it often means billing. The inputs look the same and the model is still wrong.
- **Label drift (prior shift)**: the mix of correct answers changes. A sale doubles the share of returns tickets.

**Monitoring** watches three layers, each with a different delay:

1. **Inputs**, at once: their statistics against a reference period (the training data or a known good week). Missing values, new categories, words the model has never seen, shifts in numeric distributions.
2. **Outputs**, at once: the distribution of predictions and confidence scores. A model that suddenly sends 40% of tickets to one team, or becomes much less confident, is telling you something.
3. **Quality**, when labels arrive: accuracy, F1 and per-slice scores on real outcomes. This is the one that matters, and the slowest: labels can take hours (a human handles the ticket), weeks (a loan is repaid or not) or never.

Input and output signals are early warnings that tell you where to look; labels confirm whether quality actually fell.

## Deep dive

**Population stability index (PSI).** Split a numeric feature into bins by the reference data's quantiles (ten groups of equal size is common), measure the share of reference and current values in each bin, and sum `(current - reference) * ln(current / reference)`. Zero means identical shares. A widely used rule of thumb: under 0.1 stable, 0.1 to 0.25 a moderate shift worth a look, over 0.25 a major shift. PSI also works on categories, such as the mix of predicted teams, with one bin per category. Replace empty bins with a tiny share so the logarithm works.

**Kolmogorov-Smirnov (KS).** The largest gap between the two cumulative distributions of a numeric feature. It comes with a significance test, but with large samples almost any difference is "significant", so in monitoring people usually threshold the statistic itself, as with PSI.

**Out-of-vocabulary rate.** For text, the share of words the model never saw in training. It is crude and very effective: a new product line arrives with its own vocabulary long before anything else changes.

**Embedding drift.** For models that work on embeddings (Module 4.2), compare the distribution of recent embeddings with the reference: the distance between their averages, or a classifier trained to tell old from new. If a simple classifier can easily tell them apart, they have drifted.

**Outputs can hide input drift.** A classifier always predicts some class. When a new kind of ticket arrives, it is spread across the existing teams, and the predicted mix can look almost normal. In this module's project, the out-of-vocabulary rate jumps when the app launches while the PSI of predicted teams barely moves. This is why one signal is never enough.

**Choosing thresholds.** Look at the signals over several normal weeks first. A threshold sits above the normal range by a margin; a threshold inside it raises alarms every week and teaches people to ignore them (alert fatigue, Module 6.6). Alarm on a signal that lasts (two weeks in a row, or a rolling window) when single weeks are noisy. Check per slice, too: a shift inside one customer group can disappear in the overall numbers.

**Labels and their delay.** Plan how labels arrive: human review of a sample, outcomes recorded later, user feedback. Monitor the delay itself. When labels come from a human team, the team's labelling rules (Module 5.1) matter: if agents start labelling differently, accuracy "drops" without the model changing. Check agreement on a small double-labelled sample.

**What to log in production.** For each prediction: the model version, the input (or what you may keep of it under your retention rules), the output and its confidence, and an id that later joins it with the label. Without the join, you can never measure accuracy on live traffic.

## Technical example

Compare a reference week with a normal week and a launch week, using the out-of-vocabulary rate and the PSI of predicted teams:

```python
import math

def psi(ref, cur):
    teams = sorted(set(ref) | set(cur))
    total = 0.0
    for t in teams:
        r = max(ref.get(t, 0) / sum(ref.values()), 0.0001)
        c = max(cur.get(t, 0) / sum(cur.values()), 0.0001)
        total += (c - r) * math.log(c / r)
    return round(total, 4)

vocab = {"card", "charged", "refund", "parcel", "late", "courier", "broken", "return", "kettle", "lid"}
def oov(texts):
    words = [w for t in texts for w in t.split()]
    return round(sum(w not in vocab for w in words) / len(words), 3)

reference = {"billing": 100, "delivery": 100, "returns": 100, "technical": 100}
normal = {"billing": 104, "delivery": 97, "returns": 99, "technical": 100}
launch = {"billing": 112, "delivery": 108, "returns": 98, "technical": 82}

print("normal week: PSI", psi(reference, normal), " OOV", oov(["card charged", "parcel late", "kettle lid broken"]))
print("launch week: PSI", psi(reference, launch), " OOV", oov(["app wont pair kettle", "firmware update failed", "card charged"]))
```

It prints:

```text
normal week: PSI 0.0006  OOV 0.0
launch week: PSI 0.014  OOV 0.667
```

The predicted mix moves a little in the launch week, well under the 0.1 line, while more than half the words are new. Watching only the predictions, you would miss it.

## Real-life scenario

A food delivery company's model estimated delivery times. After a city added bike lanes and many couriers switched from cars to e-bikes, estimates in that city were late by eight minutes on average. Input monitoring showed nothing unusual, because the model had no input for vehicle type. Output monitoring showed nothing either. The signal came from labels: actual delivery times, which arrive within the hour, compared with the estimates per city. The team added a per-city quality dashboard with an alarm on the average error, and later a vehicle-type input.

**What if** they had monitored only overall error across all cities? One city's eight-minute error averaged over forty cities is a fraction of a minute, inside normal noise. Slice your quality metrics by the groups that can change independently.

## Common mistakes

- Monitoring only the inputs, or only the outputs, and not quality once labels arrive.
- Thresholds set without looking at normal weeks, so alarms fire every week.
- Only overall metrics, so a shift in one slice disappears.
- Not logging the model version and an id with each prediction, so outcomes cannot be joined later.
- Treating every drift alarm as a reason to retrain, without asking what changed.

## Check yourself

1. Explain the difference between data drift and concept drift with one example each.
2. Why can the mix of predicted classes look normal when the inputs have drifted?
3. What does a PSI of 0.3 suggest, and what would you do next?
4. Your labels arrive six weeks late. What would you monitor in the meantime?
