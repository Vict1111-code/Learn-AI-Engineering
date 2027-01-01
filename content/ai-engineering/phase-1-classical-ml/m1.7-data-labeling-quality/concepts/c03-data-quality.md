---
id: c03
title: "Data quality: checks that run before the model does"
minutes: 55
---

## In plain words

A fuel station checks every tanker before pumping its load into the tanks: the right fuel, the right amount, no water. Models never complain about bad data; they quietly learn from it. Data checks are the station's checks for every new file: the right types, sensible ranges, no copies, and numbers that look like last week's. Copies are the sneakiest problem: if the same record is in training and in testing, the test becomes an open-book exam. Remember: check the data at the door, every time, before the model sees it.

## Concept

Models do not crash on bad data. They quietly learn from it. A price in the wrong unit, a file loaded twice, or a column that stopped updating in March produces a model that trains without errors and is wrong in production. **Data checks** are tests for data: they run every time new data arrives and stop the pipeline when something is off. This lesson covers what to check, the duplicate problem that inflates scores, and the short document that should travel with every dataset.

## Deep dive

**Check each cell.** Is it present, is it the right type, is it within a sensible range, is it one of the allowed values? These rules come from someone who knows the business: "a parcel cannot weigh minus two kilograms". You write this gate in Exercise E04.

**Check each file.** Row count compared with last time, share of missing values per column, share of each label, and the latest timestamp. A feed that stopped is often only visible here, because every cell in the old rows is still valid.

**Check for shifts.** Compare the new batch with a trusted one. A median that jumps by 100 times means a unit changed. Use medians or percentiles rather than means, so that a single huge value does not raise a false alarm.

**Stop, warn or repair?** Decide for each rule. *Stop* when the model would be harmed, such as a missing key column. *Warn* when someone should look, such as 3% more gaps than usual. *Repair* only with a rule that is written down, and count how many rows it touched. Never repair silently.

**Duplicates across the split.** If the same record is in both training and test, the model can score by remembering. Exact copies are easy to find. *Near* copies are the dangerous kind: the same complaint sent twice, ten photos of one plant, one patient's three visits. The cure is to split by the thing that repeats (customer, plant, patient), so that all its rows land on one side. Clean text before comparing: lower case, no extra spaces.

**Who is missing?** Every check above looks at rows you have. Ask also about those you do not. Data gathered through a phone app has no customers without smartphones. The model will still make decisions about them.

**A dataset needs a data sheet.** One page: where the data came from and when, who labelled it and with which guideline version, agreement, known problems, what it should *not* be used for, personal data and permission, and the version hash from Module 1.6. Write it for the colleague who finds the file in two years.

**Privacy.** Collect only what the task needs, remove names and phone numbers before labeling, and set a date for deletion. Data you do not hold cannot leak.

## Technical example

```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit, train_test_split

rng = np.random.default_rng(9)
n = 600
X = rng.normal(size=(n, 12))
y = ((X[:, 0] + rng.normal(scale=1.5, size=n)) > 0).astype(int)      # a weak signal
copies = rng.integers(1, 5, n)                                       # each record was exported 1 to 4 times
origin = np.repeat(np.arange(n), copies.tolist())
Xd = X[origin] + rng.normal(scale=0.01, size=(len(origin), 12))      # almost identical, not exactly
yd = y[origin]
print("rows:", len(yd), "  exact duplicate rows:", len(Xd) - len(np.unique(Xd, axis=0)))

def score(train, test):
    return RandomForestClassifier(200, random_state=0, n_jobs=1).fit(Xd[train], yd[train]).score(Xd[test], yd[test])

rows = np.arange(len(yd))
random_split = train_test_split(rows, test_size=0.25, random_state=0)
grouped = next(GroupShuffleSplit(1, test_size=0.25, random_state=0).split(Xd, yd, groups=origin))
print("random split:              ", round(score(*random_split), 3))
print("copies kept on one side:   ", round(score(*grouped), 3))
```

Running it prints:

```text
rows: 1511   exact duplicate rows: 0
random split:               0.95
copies kept on one side:    0.633
```

The signal here is weak, and each record was exported between one and four times with tiny differences, as happens when two systems round numbers differently. The usual check, "are there exact duplicate rows?", reports 0, so everything looks fine. The random split then gives an accuracy of 0.95: for most test rows, an almost identical copy with the same label sits in training, and the forest simply finds it. Keeping all copies of a record on the same side gives 0.633, which is the truth. A difference of 32 points came only from how the rows were divided.

## Real-life scenario

Every night an online shop retrains its price model. On a Tuesday a supplier begins to send prices in kobo instead of naira. Types are fine, nothing is missing, and training finishes in green. What if there is no check on the median? For six days the shop suggests prices 100 times too high for that supplier's products, and customers share the screenshots. The check that would have stopped it takes ten lines: compare the median price per supplier with last week's, and stop if it moves by more than a factor of two.

## Common mistakes

- Checking types and nothing else.
- Looking only for exact duplicates.
- Splitting by row when customers, patients or devices repeat.
- Alerts so frequent that everyone ignores them.
- Repairing data silently, so nobody learns that the source is broken.

## Check yourself

1. Every cell in a file is valid, and the file is still wrong. Give two examples.
2. Why is the median a better alarm than the mean?
3. What if ten photos show the same plant? How do you split them, and what happens if you do not?
4. Which three facts about a dataset would you most want to know before training on it?
