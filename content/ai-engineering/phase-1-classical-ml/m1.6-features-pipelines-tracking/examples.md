# Worked examples: Features, pipelines and tracking

All data below is synthetic and generated with fixed seeds. The numbers in Examples 1 to 6 come from the lesson snippets. Examples 7 to 11 are small enough to run here: press Run and you get the same digits.

## Example 1. One ratio beats a bigger model

Loan applications with income, debt and hour. Logistic regression on raw columns: test AUC 0.703. With the log of debt over income: 0.745. With the hour on a circle as well: 0.774. Boosted trees go from 0.755 to 0.757 with the same additions.

**Scenario.** A team plans to replace its logistic regression with boosting to gain five points. *What if they first ask a loan officer what matters?* Two features close the gap, and the bank keeps a model it can explain to the regulator.

## Example 2. A great model of nothing

120 rows, 5,000 random columns, labels that depend on none of them. Choosing the 20 best columns before cross-validation gives accuracy 0.867. The same steps inside a pipeline give 0.45.

**Scenario.** A lab reports a marker panel that predicts an illness with 87% accuracy. *What if the markers were chosen using all the patients?* The result will not repeat on the next group of patients. This is one of the first things a careful reviewer checks.

## Example 3. The city nobody trained on

A pipeline trained on Lagos, Abuja and Kano receives a customer from Enugu with no income. It produces a prediction: the unknown city becomes three zeros, the income is filled with the training median, and a flag records that it was missing.

**Scenario.** The company opens in a new city on Monday. *What if the encoder had raised an error instead?* Every applicant from that city would see a failure page, and the first report would come from an angry branch manager.

## Example 4. A useful column that made things worse

Late parcels with 1,500 drivers. Distance only: test AUC 0.678. Driver averages computed on the same rows: training 0.891, test 0.623. Out-of-fold averages with smoothing: training 0.701, test 0.691.

**Scenario.** A colleague shows you the 0.891 and asks to ship. *What do you ask for?* The test score, and how the driver column was computed. A gap of 27 points between training and test answers both questions.

## Example 5. Depth 8 "beats" depth 4

Over eight seeds, depth 4 averages 0.720 (from 0.680 to 0.765) and depth 8 averages 0.731 (from 0.705 to 0.780).

**Scenario.** Two engineers each run one setting once and argue about the result. *What if both had logged eight seeds?* They would see two overlapping ranges and a one-point difference in the averages, and spend the afternoon on something that matters.

## Example 6. The file that changed quietly

Changing one cell by 0.001 changes the data version stored with the run.

**Scenario.** A model that scored 0.84 on Tuesday scores 0.79 on Thursday with identical settings. *What if the tracker stores a data version?* You see at once that the data differs, instead of spending a night changing settings.

## Example 7. The leak, with and without a pipeline

Example 2 in a form you can run: 100 patients, 2,000 random markers and labels that depend on none of them. The classifier is as simple as it gets: each new row goes to the class whose average it is closer to. The only difference between the two lines is **where** the 20 best columns are chosen.

```python
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(size=(100, 2000))          # 2,000 random "markers"
y = np.array([0, 1] * 50)                 # labels that depend on none of them
folds = np.arange(100) % 5

def top_columns(X, y, n=20):
    diff = X[y == 1].mean(axis=0) - X[y == 0].mean(axis=0)
    return np.argsort(-np.abs(diff))[:n]

def nearest_mean_accuracy(Xtr, ytr, Xte, yte):
    m0, m1 = Xtr[ytr == 0].mean(axis=0), Xtr[ytr == 1].mean(axis=0)
    pred = (((Xte - m1) ** 2).sum(axis=1) < ((Xte - m0) ** 2).sum(axis=1)).astype(int)
    return (pred == yte).mean()

chosen = top_columns(X, y)                # chosen with ALL rows, before cross-validation
leaky, honest = [], []
for f in range(5):
    tr, te = folds != f, folds == f
    leaky.append(nearest_mean_accuracy(X[tr][:, chosen], y[tr], X[te][:, chosen], y[te]))
    inside = top_columns(X[tr], y[tr])    # chosen inside the fold, as a pipeline does
    honest.append(nearest_mean_accuracy(X[tr][:, inside], y[tr], X[te][:, inside], y[te]))
print(f"columns chosen before the split: accuracy {np.mean(leaky):.2f}")
print(f"columns chosen inside each fold: accuracy {np.mean(honest):.2f}")
```

It prints:

```text
columns chosen before the split: accuracy 0.91
columns chosen inside each fold: accuracy 0.52
```

Chosen with all rows, the 20 columns already "know" the labels of the test folds, and the score is 0.91. Chosen inside each fold, they know nothing about the held-out rows, and the score is 0.52, the coin flip that it should be. In a pipeline the selector is one of the steps, so it is re-fitted inside every fold without anyone having to remember.

**Scenario.** A research group finds 20 blood markers out of 2,000 that "predict" a disease. *What if a reviewer asks where the markers were chosen?* If the answer is "on all the patients", the 91% is worth nothing. Rerun it with the choice inside the folds before anyone writes a paper.

## Example 8. Driver averages that know the answer

Example 4 with the noise turned up: 600 drivers, about 5 parcels each, and lateness that has **nothing** to do with the driver. A useful feature should therefore score an AUC of about 0.5.

```python
import numpy as np

rng = np.random.default_rng(1)
n = 3000
driver = rng.integers(0, 600, n)              # 600 drivers, about 5 parcels each
late = (rng.random(n) < 0.3).astype(int)      # lateness has nothing to do with the driver
folds = np.arange(n) % 5

def encode(fit_rows, apply_rows, smoothing=0.0):
    overall = late[fit_rows].mean()
    sums = np.zeros(600)
    counts = np.zeros(600)
    np.add.at(sums, driver[fit_rows], late[fit_rows])
    np.add.at(counts, driver[fit_rows], 1)
    rate = np.full(600, overall)                # a driver with no rows gets the overall rate
    seen = counts + smoothing > 0
    rate[seen] = (sums[seen] + smoothing * overall) / (counts[seen] + smoothing)
    return rate[driver[apply_rows]]

def auc(score, y):
    order = np.argsort(score, kind="stable")
    ranks = np.empty(len(score))
    ranks[order] = np.arange(1, len(score) + 1)
    for v in np.unique(score):                  # ties share their average rank
        ranks[score == v] = ranks[score == v].mean()
    pos = y == 1
    return (ranks[pos].sum() - pos.sum() * (pos.sum() + 1) / 2) / (pos.sum() * (~pos).sum())

everyone = np.arange(n)
same_rows = encode(everyone, everyone)
oof = np.zeros(n)
for f in range(5):
    oof[folds == f] = encode(everyone[folds != f], everyone[folds == f], smoothing=10)
print(f"driver average from the same rows: AUC {auc(same_rows, late):.3f}")
print(f"out of fold, smoothed:             AUC {auc(oof, late):.3f}")
```

It prints:

```text
driver average from the same rows: AUC 0.781
out of fold, smoothed:             AUC 0.504
```

Computed on the same rows, the driver average scores 0.781, because each parcel's own outcome is part of its driver's number. With five parcels a driver, one late parcel moves the number a lot. Out of fold and smoothed, the score is 0.504: no signal, which is the truth. Exercise E02 builds this safe version.

**Scenario.** A feature report ranks `driver_late_rate` as the strongest column. *What if you recompute it out of fold?* If its AUC falls to 0.5, the column was reading the answer, and the model built on it will disappoint on the first new week.

## Example 9. One income, two meanings

A scaler learns a mean and a spread. Fitted on training incomes, it is a ruler. Fitted again on the test rows, each set is measured with its own ruler.

```python
import numpy as np

train = np.array([120_000, 150_000, 180_000, 200_000, 250_000], float)   # monthly income, naira
test = np.array([150_000, 300_000, 450_000], float)

mean, std = train.mean(), train.std()
print("scaled with training numbers:", ((test - mean) / std).round(2).tolist())
print("scaled with its own numbers: ", ((test - test.mean()) / test.std()).round(2).tolist())
print("150,000 in training was:      ", round(float((150_000 - mean) / std), 2))
```

It prints:

```text
scaled with training numbers: [-0.68, 2.71, 6.1]
scaled with its own numbers:  [-1.22, 0.0, 1.22]
150,000 in training was:       -0.68
```

With the training ruler, an income of ₦300,000 is 2.71 spreads above the training mean: a high earner, which is true. With the test rows' own ruler, it is 0.0, exactly average, and ₦150,000 becomes -1.22 instead of -0.68. The model learned its weights on the training ruler, so it reads the second version wrongly, and nothing warns you. Exercise E01 stores the numbers in `fit` and only uses them in `transform`.

**Scenario.** A batch job scores each day's applicants by scaling "today's file" on its own. *What if one day only rich applicants apply?* They all look average, and the model treats them as average. Fit once on training rows and keep the numbers.

## Example 10. The data version in the run id

Example 6, runnable. The data version is a fingerprint of the bytes of the table, and the run id is a fingerprint of the settings together with that version, as in Exercise E04.

```python
import hashlib
import json

import numpy as np

def data_version(X):
    return hashlib.sha256(np.ascontiguousarray(X, dtype="<f8").tobytes()).hexdigest()[:12]

def run_id(number, params, version):
    text = json.dumps({"params": params, "data_version": version}, sort_keys=True)
    return f"{number:04d}-{hashlib.sha256(text.encode()).hexdigest()[:12]}"

X = np.arange(12, dtype=float).reshape(4, 3) / 10
params = {"max_depth": 4, "learning_rate": 0.1, "seed": 7}
print("Tuesday's data: ", data_version(X), run_id(1, params, data_version(X)))
X2 = X.copy()
X2[2, 1] += 0.001                                    # one cell, quietly changed
print("Thursday's data:", data_version(X2), run_id(2, params, data_version(X2)))
print("same settings in another order:", run_id(1, dict(reversed(list(params.items()))), data_version(X)))
```

It prints:

```text
Tuesday's data:  2efbdb0ca412 0001-2b2029ce4446
Thursday's data: 86ce488914cf 0002-bc02cdafbb97
same settings in another order: 0001-2b2029ce4446
```

Changing one cell by 0.001 changes the data version from `2efbdb0ca412` to `86ce488914cf`, and so the run id changes too, with identical settings. The same settings written in another order give the same id, because `sort_keys=True` puts the keys in one order before hashing.

**Scenario.** A model scored 0.84 on Tuesday and 0.79 on Thursday, and the settings are the same. *What if the tracker had stored only the settings?* Both runs would look identical, and you would spend a night changing settings that were never the problem.

## Example 11. Midnight is next to 11 p.m.

Hour of the day as a plain number says that 11 p.m. and midnight are 23 hours apart. Written as a point on a circle (a sine and a cosine), they are neighbours again.

```python
import numpy as np

hours = np.array([23, 0, 12])
raw_gap = abs(hours[0] - hours[1])
angle = 2 * np.pi * hours / 24
circle = np.column_stack([np.sin(angle), np.cos(angle)])
print("11 p.m. to midnight as a number:", raw_gap, "hours apart")
print("on the circle:", round(float(np.linalg.norm(circle[0] - circle[1])), 3))
print("midnight to noon on the circle:", round(float(np.linalg.norm(circle[1] - circle[2])), 3))
```

It prints:

```text
11 p.m. to midnight as a number: 23 hours apart
on the circle: 0.261
midnight to noon on the circle: 2.0
```

On the circle, 11 p.m. and midnight are 0.261 apart, and midnight and noon are 2.0 apart, the largest possible distance. Lesson 1 uses the same two columns for the hour of a loan application.

**Scenario.** A fraud model at a payments company sees many attacks between 11 p.m. and 1 a.m. *What if the hour stays one number?* A linear model cannot say "late at night", because late night is at both ends of the scale. Two columns on a circle fix that.
