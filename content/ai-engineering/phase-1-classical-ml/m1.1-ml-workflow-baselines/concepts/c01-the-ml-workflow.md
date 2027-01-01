---
id: c01
title: The machine learning workflow, end to end
minutes: 45
---

## In plain words

Think of a tailor in Aba. Before cutting any cloth, the tailor asks what the dress is for, takes measurements, and pins a paper pattern. Only then do the scissors come out, and the first fitting shows what to change. Machine learning works the same way: first decide what you want to predict and how you will judge it, then try the simplest thing, then improve it one fitting at a time. The one thing to remember: a clever model for the wrong question is still the wrong dress.

## Concept

A machine learning project is a loop, not a single act of "training a model". You frame a business question as a prediction problem, gather and inspect data, decide how you will judge success, build the simplest possible reference, and only then try something cleverer. Each lap through the loop either teaches you something about the data or moves the metric. Teams that skip the early steps usually discover, months later, that they solved the wrong problem very accurately.

## Deep dive

**1. Frame the problem.** Start from a decision, not an algorithm. "Which customers will cancel next month?" is a decision problem: someone will phone the top customers and offer a discount. That tells you the prediction target (cancelled within 30 days: yes or no), the unit of prediction (one customer at one date), who acts on it, and what a mistake costs. A missed churner costs a lost customer; a false alarm costs a wasted discount. Those costs are rarely equal, and they decide which metric matters later.

**2. Supervised, unsupervised, and what you actually have.** If every row has a known outcome you can learn from, the task is *supervised*: classification when the outcome is a category (churn yes or no), regression when it is a number (monthly spend). If there are no outcomes and you want structure, such as customer segments, it is *unsupervised* (Module 1.5). Check early that labels exist, that they are trustworthy, and that they will be available at prediction time in the same form. Labels that arrive 90 days late change what you can do.

**3. Data and splits.** Inspect the data before modelling: row counts, missing values, class balance, units, date ranges, duplicates. Then decide how to split it (next concept). Do this before you look at results, so the split is not tuned to flatter the model.

**4. Metric and baseline.** Pick one primary metric tied to the decision, and compute what a trivial predictor scores (concept three). Without a baseline a number like "88% accurate" has no meaning.

**5. Model, iterate, error analysis.** Fit a simple model, compare with the baseline on validation data, look at the rows it gets wrong, and let those errors suggest features or data fixes. Add complexity only when the errors justify it.

**6. Final test, report, hand over.** Touch the held-out test set once, report the number with its uncertainty, document assumptions, and write down how the model will be monitored. Deployment and monitoring come in Phase 5; here you practise leaving a trail someone else can follow.

## Technical example

```python
import numpy as np

rng = np.random.default_rng(0)
n = 2000
churned = (rng.random(n) < 0.12).astype(int)   # synthetic: about 12% churn
print("share churned:", round(churned.mean(), 3))      # 0.124
print("majority baseline accuracy:", round(1 - churned.mean(), 3))  # 0.876
```

The first two lines of any project report should look like this: how common is the thing you predict, and what does doing nothing score? Here a model must beat 0.876 accuracy before it has learned anything.

## Real-life scenario

A mobile-data reseller in Lagos asks for a churn model. The analyst jumps straight to a gradient boosting library, tunes it for two weeks, and reports 90% accuracy. A reviewer asks for the baseline: predicting "will not churn" for everyone scores 87.6%. The two weeks of tuning bought 2.4 points, and nobody has checked whether the retention team can even act on the top predictions in time. What if the analyst had begun with framing? She would have learned that retention calls happen on Mondays using data from the previous Friday, so features computed from weekend usage cannot be used. A model that uses them looks better in testing and is impossible to run in production.

## Common mistakes

- Starting with an algorithm instead of a decision.
- Treating accuracy as the goal without checking the class balance.
- Using information that will not exist at prediction time.
- Looking at the test set repeatedly while iterating, which quietly turns it into training data.
- Not writing down the metric before seeing results, then choosing the one that looks best.

## Check yourself

1. For "predict how many parcels will arrive tomorrow", name the target, the unit of prediction and the type of task.
2. Why must the metric be chosen before the first model is trained?
3. What if the labels for your training data arrive 60 days after the event, but your decision is needed in 7 days? Describe one consequence for the design.
4. Write the two lines of a project report that should come before any model result.
