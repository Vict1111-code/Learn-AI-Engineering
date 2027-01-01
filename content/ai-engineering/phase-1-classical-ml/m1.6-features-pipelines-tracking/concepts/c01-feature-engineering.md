---
id: c01
title: "Features: showing the model what you already know"
minutes: 60
---

## In plain words

A good loan officer does not look at income and debt separately. The officer asks: how much of the income already goes to debt? Feature engineering is writing that question down as a new column, so the model can see it at a glance. A clock is a circle, so 11 p.m. should sit next to midnight, not far away from it. Every new column must be something you really know at the moment you predict, not something you only learn later. Remember: put what you know about the business into the columns, and use only what is known at prediction time.

## Concept

A **feature** is a column the model learns from. **Feature engineering** means rewriting raw columns so the useful pattern is easy to see: a ratio instead of two amounts, a day of the week instead of a timestamp, a count of recent events instead of a log file. It is how what you know about the business gets into the model. Simple models gain the most from it, because they can only combine columns in simple ways. A good feature can be worth more than a better algorithm, and it is usually cheaper to run and easier to explain.

## Deep dive

**Start from the decision, not from the columns.** Ask an expert what they would look at. A loan officer does not think "debt is 400,000". They think "debt is four months of income". That sentence is a feature: `debt / income`.

**Ratios and differences.** Two amounts that only make sense together should be combined. A linear model adds weighted columns, so it can learn `a - b` by itself but never `a / b`. Take care with zero denominators: decide what the ratio should mean there and write that rule down.

**Logs for long tails.** Incomes, prices and counts often have a few huge values. `log` turns "twice as much" into an equal step everywhere, so a few giants no longer dominate. Use `np.log1p` when zeros are possible. The log of a ratio is also the difference of two logs, which linear models handle well.

**Time.** A raw hour says 23 and 0 are far apart, although they are neighbours. Put the hour on a circle with two columns, `sin(2*pi*h/24)` and `cos(2*pi*h/24)`. Other useful time features are day of week, days since the last event, and counts over the last 7 or 30 days.

**Categories.** One-hot encoding (one 0/1 column per value) suits a handful of values. Hundreds of values need target encoding, which has its own trap and its own lesson (lesson three).

**Missing values can be information.** A blank "employer" field may mean unemployed. Fill the gap, and also add a 0/1 "was missing" column so the model can use the fact itself.

**The availability rule.** For every feature ask: *at the moment of prediction, would I really have this value?* "Number of reminder letters sent" predicts late payment beautifully, because letters are sent after people pay late. This is leakage through time, and it is the most expensive mistake in this module.

**Trees need less help.** Trees split on thresholds, so logs and scaling change little for them, and they can approximate a ratio with many splits. They still gain from features that bring in new information, such as history or counts.

## Technical example

```python
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(3)
n = 6000
income = rng.lognormal(11.5, 0.6, n)                       # monthly income, long right tail
debt = income * rng.lognormal(-1.2, 0.7, n)                # debt grows with income
hour = rng.integers(0, 24, n)                              # hour of the application
night = np.cos(2 * np.pi * (hour - 1) / 24)                # riskiest around 1 a.m.
logit = 1.3 * np.log(debt / income) + 1.0 * night
y = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)

raw = np.column_stack([income, debt, hour])
ratio = np.column_stack([raw, np.log(debt / income)])
cyclic = np.column_stack([ratio, np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24)])
tr, te = slice(0, 4000), slice(4000, n)

def auc(model, X):
    return roc_auc_score(y[te], model.fit(X[tr], y[tr]).predict_proba(X[te])[:, 1])

for name, X in (("raw columns", raw), ("+ log debt ratio", ratio), ("+ hour as a circle", cyclic)):
    linear = auc(make_pipeline(StandardScaler(), LogisticRegression()), X)
    boosted = auc(HistGradientBoostingClassifier(max_iter=100, learning_rate=0.05, random_state=0), X)
    print(f"{name:<20} logistic {linear:.3f}   boosting {boosted:.3f}")
```

Running it prints:

```text
raw columns          logistic 0.703   boosting 0.755
+ log debt ratio     logistic 0.745   boosting 0.755
+ hour as a circle   logistic 0.774   boosting 0.757
```

The data is synthetic: default risk depends on the debt-to-income *ratio* and peaks for applications made around 1 a.m. With the raw columns the logistic regression reaches a test AUC of 0.703. Adding one column, the log of the ratio, lifts it to 0.745. Putting the hour on a circle lifts it again to 0.774. The boosted trees start higher, at 0.755, because they can approximate both patterns by themselves, and they barely move (0.755, then 0.757). With the right features the simple model ends up **ahead** of the complicated one. That is not a law, but it is common when you know something true about the problem and write it down.

## Real-life scenario

A lender in Lagos adds the column `days_since_last_reminder` and the model's test AUC jumps from 0.77 to 0.95. The team celebrates. What if nobody asks when that value becomes known? Reminders go out only after a payment is late, so the column contains the answer. In production every new applicant has no reminders, the column is empty, and the model is worse than the old one. The fix is a rule for every feature: store the date each value became known, and build training rows using only values known before the decision.

## Common mistakes

- Using a value that is only known after the event you are predicting.
- Dividing by a column that can be zero, without deciding what that case means.
- Feeding hour, weekday or month as a plain number to a linear model.
- Filling gaps silently, and losing the fact that the value was missing.
- Creating hundreds of features and keeping those that look good on the test set.

## Check yourself

1. Why can a logistic regression learn `income - debt` but not `debt / income`?
2. What does the circle encoding say about 23:00 and 00:00 that the raw hour does not?
3. What if a feature lifts AUC from 0.77 to 0.95 overnight? What do you check first?
4. Why did the ratio help the logistic regression by four points and the boosted trees by none?
