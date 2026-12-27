---
id: c02
title: A model you can see, built from nothing but arrays
minutes: 55
---

## Concept

The word "model" sounds like magic, so we will remove the magic by building one. The simplest honest classifier is the **nearest centroid**. To *fit* it, you take each class of training examples and compute its centre, the average of its feature vectors. To *predict* a new example, you measure which centre it is closest to, and give it that class. That is the whole algorithm. There is no mystery left once you have written it, and writing it is the point: for the rest of this course you will use bigger models, and you will trust them more wisely because you know what the small one actually did.

Before the model comes the shape of the data. Features live in a table: one row per example, one column per feature. NumPy holds that table as an array, and lets you do arithmetic on whole rows and columns at once, which is both faster and clearer than Python loops.

## Deep dive

**Fit.** For each label, select the training rows with that label and average them down the columns. The result is one centre per class, a point in the same feature space as the data.

**Predict.** For a new row, compute its distance to each centre and pick the smallest. "Distance" here is ordinary straight-line (Euclidean) distance: the square root of the sum of squared differences. You do not even need the square root to compare distances, since whichever squared distance is smallest also has the smallest root, but we keep it for clarity.

**Why it can work.** If each class really does cluster around a different centre, new examples of that class will tend to land near it. **Why it can fail.** If the classes are not blobs around a point, say one class forms a ring around the other, the centre is in the wrong place and the model is hopeless. Knowing *when* a model's assumption fits the data is more of the job than running it.

Two practical notes that return in lesson 3. First, distance treats every feature equally, so a feature measured in thousands drowns a feature measured in fractions; you fix that by **scaling**, and you must scale using the training statistics only. Second, the centre is an average, and an average is dragged by outliers, which is exactly the lever a data-poisoning attacker pulls in lesson 6.

## Technical example

Here is the whole classifier in NumPy: fit two centres, then predict. The data is tiny and made up, two features, two classes.

```python
import numpy as np

X = np.array([[1.0, 1.0], [1.5, 2.0], [2.0, 1.5],      # class 0, lower-left
              [6.0, 5.0], [5.5, 6.0], [6.5, 5.5]])      # class 1, upper-right
y = np.array([0, 0, 0, 1, 1, 1])

def fit(X, y):
    labels = np.unique(y)
    centres = np.array([X[y == c].mean(axis=0) for c in labels])
    return labels, centres

def predict(X, labels, centres):
    # distance from every row to every centre, then pick the nearest
    dists = np.linalg.norm(X[:, None, :] - centres[None, :, :], axis=2)
    return labels[dists.argmin(axis=1)]

labels, centres = fit(X, y)
print("centres:", centres.tolist())
new = np.array([[1.2, 1.3], [6.0, 6.0], [4.0, 4.0]])
print("predictions:", predict(new, labels, centres).tolist())
```

It prints:

```text
centres: [[1.5, 1.5], [6.0, 5.5]]
predictions: [0, 1, 1]
```

The first two new points fall squarely in a class. The third, `[4.0, 4.0]`, sits between the blobs and is handed to class 1 because it is a touch closer, a reminder that the model always answers, even when it should hesitate. Exercise E03 is this classifier, and E04 asks what it got wrong.

## Real-life scenario

A small team wants to flag unusual logins. They have features like hour-of-day and bytes-transferred, labelled "normal" or "odd" from past review. A nearest-centroid model learns a centre for each and flags new logins near the "odd" centre. It works well while odd logins really do cluster, say late at night with large transfers.

Then an attacker logs in at a perfectly normal hour with a normal transfer size, and the model waves them through, because the point sits near the "normal" centre. The model was never wrong about its blobs; it simply never modelled the case the attacker chose.

*What if the team had checked which logins the model got wrong, instead of only its overall score?* They would have seen it never catches a "normal-looking" intrusion, and known not to rely on it alone. This is why lesson 3 is about looking at the mistakes, not the average.

*What if one feature were in bytes (up to millions) and another in hours (0 to 23)?* Distance would be almost entirely about bytes, and hour-of-day would be ignored. Scaling, done on the training set only, fixes it.

## Common mistakes

- Expecting a blob model to work when the classes are not blobs.
- Letting one large-scale feature dominate the distance; not scaling.
- Scaling with statistics from the whole dataset, which leaks the test set (lesson 1).
- Trusting a single prediction as certainty; the model always picks something.
- Forgetting that the centre is an average, and averages move when data is poisoned.

## Check yourself

1. Describe fit and predict for a nearest-centroid classifier in one sentence each.
2. Give a shape of data where this model must fail, and say why.
3. Why can an unscaled feature in large units make the model ignore the others?
4. Where must the scaling statistics come from, and why?
5. Why does looking at the model's mistakes tell you more than its overall accuracy?

## Sources

Composed from the NumPy beginner's guide, the scikit-learn documentation on the nearest-centroid classifier, and StatQuest's machine learning fundamentals.
