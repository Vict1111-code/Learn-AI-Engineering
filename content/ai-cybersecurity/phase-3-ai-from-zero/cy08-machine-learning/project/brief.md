# Project: One dataset, honestly

## The real problem

Anyone can paste a dataset into a library and print a 99% accuracy. The job this module trains is the opposite: to build a small model you fully understand, measure it in a way that cannot flatter it, and say plainly where it would fail, how it could be fooled, and how its training data could be poisoned. A model shipped without that honesty is how a team ends up trusting a detector that catches nothing.

You will take one labelled dataset, carry it from raw rows to an honest write-up, and leave behind both the model and the reasons someone should or should not rely on it.

## The dataset

Use the synthetic dataset in `files/` (run `make_data.py` to create `logins.csv`), or bring your own small labelled dataset that you own. The synthetic one is made up: logins with a few numeric features and a label, `0` for normal and `1` for suspicious, with suspicious logins rare, as they are in life. It is labelled synthetic on purpose, so nothing real is at stake.

## What you build

A folder `cy08-model` in your solutions repo, with:

```text
split.py         a reproducible train/test split (seeded), with a check that nothing overlaps
model.py         fit and predict for the nearest-centroid classifier, from lesson 2
report.md        the honest write-up (see below)
metrics.json     your model's precision, recall and F1 on the test set, and the baseline's accuracy
checks.py        your poisoning check (flipped labels vs a trusted record) and your robustness measure (smallest nudge)
```

`report.md` must, in plain language:

1. State the baseline accuracy and why your model has to be judged against it, not against accuracy alone.
2. Give precision and recall on the **test** set, and say what they mean at this dataset's base rate.
3. Name one kind of input the model will miss, and why.
4. Show the smallest nudge that flips one confident prediction, and say whether that makes the model brittle.
5. Describe how this training set could be poisoned, and the check you ran for it.
6. End with one sentence: should anyone rely on this model alone, and if not, what second layer belongs behind it.

## How to work

1. Split first, with a seed. Prove no row is in both sets.
2. Scale features using the training set only (no leak).
3. Fit the model on train, predict on test. Compute the baseline too.
4. Measure honestly: precision and recall, not accuracy.
5. Run the poisoning check and the robustness measure.
6. Write the report last, and keep it readable by someone who has not done the course.

## Check yourself before you submit

Run `files/self_check.py` on your folder. It is not a grader; it catches the obvious misses: a file missing, metrics.json without precision and recall, a report that never mentions the baseline or a second layer. Green is the floor.

**Note.** The data is synthetic and labelled as such. Keep real personal data out of this project entirely.
