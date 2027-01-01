---
id: c03
title: "Many categories: target encoding without cheating"
minutes: 55
---

## In plain words

A dispatch office has 800 drivers. One column per driver would give 800 columns that are almost all empty. Instead you can write each driver's usual late rate as one number. But if a parcel's own lateness is part of its driver's number, the column already contains the answer, and a driver with one parcel looks perfectly predictable. So each row gets a number computed from the other rows, and drivers with few parcels are pulled towards the overall average. Remember: a row must never see its own answer in its features.

## Concept

Some of the most useful columns are categories with hundreds or thousands of values: driver, shop, postcode, product. One-hot encoding would create a column for each, most of them nearly empty. **Target encoding** replaces each value with one number: the average outcome for that value, such as this driver's late rate. It is compact and often powerful. It is also built from the answers, so doing it carelessly hands the model the solution. This lesson shows the safe version, which you write in Exercise E02.

## Deep dive

**Why the naive version cheats.** Take a driver with one parcel, which was late. Their average is 1.0, so the encoded value *is* the label of that row. The model learns "trust this column completely". For new parcels the same column is only a noisy guess, so that trust is misplaced. With many rare categories this can make the model worse than not using the column at all.

**Fix one: out-of-fold encoding.** Split the training rows into folds. Encode each fold using averages computed from the *other* folds only. No row ever contributes to its own encoded value, so the model sees the column in training as it will see it in production: as a guess made from other rows.

**Fix two: smoothing.** An average of two parcels is mostly luck. Blend it with the overall average:

`encoded = (n * category_mean + m * global_mean) / (n + m)`

Here `n` is the number of rows and `m` is how many imaginary "average" rows you add. With `m = 5`, a driver with one late parcel is pulled most of the way back to the overall rate, while a driver with 500 parcels hardly moves. Treat `m` as a setting to tune.

**New categories** get the global mean, which says "I know nothing special about this one".

**At prediction time** use one table, computed from *all* the training rows with the same smoothing. The folds are only for producing the training column.

**In practice** scikit-learn has `TargetEncoder`, whose `fit_transform` does this cross-fitting for you. For that reason `fit(X, y).transform(X)` on training rows gives a different and unsafe result. Use it inside a pipeline.

**Other options.** Group rare values into "other" and one-hot the rest. Use the *count* of each value (a busy shop behaves differently from a new one), which never touches the labels. Tree libraries can also handle categories directly, up to a limit. Later in the course you will use learned embeddings.

**Watch time.** If the data has dates, averages must come from the past only. A driver's late rate for March must not include April.

**Fairness and privacy.** Encoding a postcode by its default rate can bring back a protected characteristic through the back door. Ask whether the column is acceptable for the decision, not only whether it helps the score.

## Technical example

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import KFold

rng = np.random.default_rng(7)
n, drivers = 6000, 1500
driver = rng.integers(0, drivers, n)                       # about four parcels per driver
habit = rng.normal(0, 0.7, drivers)                        # some drivers really are later than others
distance = rng.normal(size=n)
y = (rng.random(n) < 1 / (1 + np.exp(-(0.8 * distance + habit[driver])))).astype(int)
tr, te = np.arange(4000), np.arange(4000, n)

def encode(fit_rows, rows, smoothing):
    mean = y[fit_rows].mean()
    total = np.bincount(driver[fit_rows], weights=y[fit_rows], minlength=drivers)
    count = np.bincount(driver[fit_rows], minlength=drivers)
    if smoothing == 0:
        table = np.where(count > 0, total / np.maximum(count, 1), mean)
    else:
        table = (total + smoothing * mean) / (count + smoothing)
    return table[driver[rows]]

def score(name, train_col, test_col):
    A = np.column_stack([distance[tr], train_col]) if train_col is not None else distance[tr, None]
    B = np.column_stack([distance[te], test_col]) if test_col is not None else distance[te, None]
    m = LogisticRegression().fit(A, y[tr])
    print(f"{name:<28} train {roc_auc_score(y[tr], m.predict_proba(A)[:, 1]):.3f}   "
          f"test {roc_auc_score(y[te], m.predict_proba(B)[:, 1]):.3f}")

score("distance only", None, None)
score("encoded on the same rows", encode(tr, tr, 0), encode(tr, te, 0))
oof = np.empty(len(tr))
for a, b in KFold(5, shuffle=True, random_state=0).split(tr):
    oof[b] = encode(tr[a], tr[b], 5)
score("out of fold, smoothing 5", oof, encode(tr, te, 5))
```

Running it prints:

```text
distance only                train 0.690   test 0.678
encoded on the same rows     train 0.891   test 0.623
out of fold, smoothing 5     train 0.701   test 0.691
```

There are 1,500 drivers and 4,000 training parcels, so fewer than three each on average. Using distance only, the test AUC is 0.678. Encoding drivers on the same rows gives a magnificent training AUC of 0.891 and a test AUC of 0.623. The column that contains real information made the model **worse than leaving it out**, because the model trusted it far too much. The out-of-fold version with smoothing looks modest in training (0.701) and reaches 0.691 on the test set, the best of the three. Notice the pattern: a large gap between training and test is the warning sign, and the honest version has almost none.

## Real-life scenario

A delivery company adds each driver's late rate to its model. Offline results look excellent, so the planners start giving "risky" drivers fewer parcels. What if the encoding was fitted on the same rows? New drivers with one unlucky delivery are marked as terrible, they lose work because of a statistical accident, and predictions get worse. With smoothing, a new driver starts at the company average and moves only as evidence builds. The team also agrees that nobody's shifts may depend on a rate computed from fewer than 30 parcels.

## Common mistakes

- Computing category averages on the rows you then train on.
- Computing them on the full dataset before the split.
- No smoothing for rare values.
- Crashing or returning `nan` for a category not seen before.
- Ignoring time order when the averages come from dated events.

## Check yourself

1. A category has one row, with label 1. What does naive encoding give, and what does smoothing with `m = 5` and a global mean of 0.2 give?
2. Why was the test AUC with naive encoding lower than with no driver column at all?
3. What if you use out-of-fold values for training, but forget smoothing? Which rows still suffer?
4. Why does encoding by *count* not need out-of-fold tricks?
