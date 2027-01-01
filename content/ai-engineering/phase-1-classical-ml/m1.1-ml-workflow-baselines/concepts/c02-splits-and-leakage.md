---
id: c02
title: Train, validation and test splits, and data leakage
minutes: 55
---

## In plain words

A teacher who wants to know if pupils really understand must give them exam questions they have not seen. If the questions leak the night before, every pupil scores 95%, and nobody learns anything about what they know. In machine learning we lock some data away so the model cannot see it while it learns, and then use it as the exam. A leak is any way the answers slip into the classroom early. The one thing to remember: if the model could see it during training, it is not an exam any more.

## Concept

A model is only useful if it works on data it has not seen. To estimate that honestly you hide part of the data from the training process. The usual arrangement is three sets: a **training set** the model learns from, a **validation set** you use to compare options and tune settings, and a **test set** you touch once at the end. **Data leakage** is any path by which information from the validation or test data, or from the future, reaches the model during training. Leakage makes results look excellent and then collapses in production.

## Deep dive

**Why three sets.** Every time you choose something because it scored well on a dataset, that dataset leaks a little into your decisions. If you try 50 settings on the same test set and keep the best, the winning score is partly luck, and the test set has become a second training set. The validation set absorbs that optimism so the test set stays honest. When data is scarce, cross-validation (concept four) replaces a single validation set.

**How to split.** A random split works when rows are independent and the future looks like the past. Three situations need more care:

- **Imbalanced classes.** With 12% positives, a small random test set can by chance contain 8% or 16%. A *stratified* split keeps the class share steady.
- **Grouped rows.** If one customer appears in many rows (one per month), all of that customer's rows must go to the same side. Otherwise the model recognises the customer rather than learning a pattern. Split by customer, not by row.
- **Time.** If you predict the future, train on earlier periods and test on later ones. A random split lets the model peek at the future.

**Preprocessing leakage.** Scaling, imputing missing values, selecting features and encoding categories all *learn* something from data, such as a mean or the "best" columns. If you fit them on the whole dataset before splitting, test information has flowed into training. The rule: split first, fit every step on the training portion only, then apply it unchanged to validation and test. A scikit-learn `Pipeline` enforces this inside cross-validation. The scikit-learn documentation on common pitfalls states the same rule: never use test data when calling `fit`.

**Target leakage.** A feature that is a consequence of the label, such as "cancellation_reason" when predicting cancellation, or "refund_issued" when predicting a complaint, is not available at prediction time. It gives near-perfect accuracy and zero real value. Ask of every column: *would I know this at the moment I must predict?*

**Seeds.** Fix the random seed of the split and save it. Otherwise nobody can reproduce your number, including you next week.

## Technical example

```python
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(0)
X = rng.normal(size=(100, 5000))        # 5000 features of pure noise
y = rng.integers(0, 2, 100)             # labels are coin flips

# Leaky: pick the best 20 columns using ALL labels, then cross-validate
X_leaky = SelectKBest(f_classif, k=20).fit_transform(X, y)
leaky = cross_val_score(LogisticRegression(max_iter=1000), X_leaky, y, cv=5).mean()

# Honest: selection happens inside each training fold
pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression(max_iter=1000))
honest = cross_val_score(pipe, X, y, cv=5).mean()
print(round(leaky, 2), round(honest, 2))   # 0.94 0.67 in one seeded run
```

There is no signal at all in this data, yet the leaky version reports 94% accuracy. Even the honest 0.67 is only noise at 100 rows; with so little data a single score is unreliable, which is exactly why concept four reports spread.

## Real-life scenario

A clinic wants to flag patients likely to miss appointments. The data has one row per appointment, and many patients have six or more rows. The team splits rows at random and reports 95% accuracy. Because the same patient is in both sets, the model has learned individual habits ("patient 4412 never comes on Mondays") and cannot generalise to new patients. What if they had split by patient? The honest score would be far lower, but it would describe how the model behaves for someone it has never seen, which is the situation in the real clinic. Exercise E03 builds the checker that would have caught this.

## Common mistakes

- Scaling or imputing the whole dataset before splitting.
- Random row splits when rows share a customer, patient or device.
- Random splits for forecasting problems.
- Tuning on the test set "just once more".
- Features built from the outcome or from later events.

## Check yourself

1. Why does fitting a scaler on all rows leak, even though no labels are used?
2. Your data has rows for 300 customers over 24 months. How do you split for a model that predicts next month's churn?
3. What if the test score is far higher than the validation score? List two leakage suspects.
4. Which columns in a loan-default dataset might be available only after the default happened?
