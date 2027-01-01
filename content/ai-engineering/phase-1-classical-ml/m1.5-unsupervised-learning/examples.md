# Worked examples: Unsupervised learning

All data below is synthetic and generated with fixed seeds. The numbers in Examples 1 to 6 come from the lesson snippets. Examples 7 to 11 are small enough to run here: press Run and you get the same digits.

## Example 1. Income bands pretending to be segments

900 customers with three hidden segments (age and visits differ) plus an unrelated `income` column in the tens of thousands. On raw columns k-means agrees with the hidden segments at ARI -0.001, which is chance. After standardising, ARI is 0.963.

**Scenario.** A marketing team builds campaigns on "segments" from unscaled data. *What if they never check the groups against anything?* They launch three campaigns aimed at income bands they could have drawn with a ruler.

## Example 2. One start versus ten

Same standardised data, 20 different seeds. With one random start the final inertia ranged from 254.7 to 633.4. With ten starts every seed returned 254.7.

**Scenario.** A teammate runs the clustering once, gets 633.4, and ships it. *What if you rerun with `n_init=10`?* The same code gives a solution that is more than twice as tight, and the answer stops depending on a random seed.

## Example 3. The elbow that is really there

Four real groups: inertia falls from 3705.6 (`k=3`) to 1169.3 (`k=4`) and then only to 1030.3 (`k=5`). Silhouette peaks at 0.676 for `k=4`, and stability at `k=4` is 0.998 against 0.800 at `k=7`.

**Scenario.** A product manager asks for seven segments "to be safe". *What if you show the stability numbers?* Seven clusters cut real groups at arbitrary places, so the segments would change every time the model is retrained.

## Example 4. A best k for nothing

Uniform noise with no groups still gives silhouette between 0.367 and 0.387, peaking at `k=4`. Stability at `k=4` is 0.850. Real data at `k=4` scores 0.676.

**Scenario.** An analyst reports "the best k is 4, silhouette 0.387" for a dataset that is mostly noise. *What if you run the same check on structureless data of the same size?* The baseline is 0.387 too, so the "finding" is an artefact.

## Example 5. Twenty columns, three factors

20 observed columns built from 3 hidden factors plus noise. The first three principal components carry 99% of the variance. Reconstruction error: 6.2615 (1 component), 0.2120 (3), 0.1813 (5), 0.0000 (20).

**Scenario.** A team wants to store sensor data cheaply. *What if they keep only three components?* They keep almost all of the signal and lose mostly noise, at about 15% of the storage.

## Example 6. Units change the answer

Multiplying one column by 1,000 (same quantity, smaller units) makes the first component carry 100% of the variance. After standardising, the first component carries 49.4%.

**Scenario.** A pipeline switches one feed from metres to millimetres during a data migration. *What if PCA runs on raw columns?* The first component quietly becomes "the column that changed units", and every downstream model shifts.

## Example 7. k-means by hand, from a bad start

Six customers of a pharmacy in Ibadan, with visits per month and basket size in thousands of naira. Both starting centres are put in the same corner on purpose. Watch the assign and update loop repair it.

```python
import numpy as np

# six customers: (visits per month, basket in thousands of naira)
X = np.array([[1, 2], [2, 1], [2, 3], [8, 8], [9, 7], [9, 9]], float)
centres = X[[0, 1]].copy()                  # a bad start: both centres in the same group

for round_ in range(1, 4):
    d = ((X[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
    labels = d.argmin(axis=1)
    centres = np.array([X[labels == j].mean(axis=0) for j in range(2)])
    inertia = ((X - centres[labels]) ** 2).sum()
    print(f"round {round_}: labels {labels.tolist()}  inertia {inertia:.2f}")
print("centres:", centres.round(2).tolist())
```

It prints:

```text
round 1: labels [0, 1, 0, 0, 1, 0]  inertia 129.50
round 2: labels [1, 1, 1, 0, 0, 0]  inertia 5.33
round 3: labels [1, 1, 1, 0, 0, 0]  inertia 5.33
centres: [[8.67, 8.0], [1.67, 2.0]]
```

After one round the groups are mixed and the inertia is 129.50. After the second round the two real groups appear and the inertia drops to 5.33. The third round changes nothing, so the loop stops. **Each round can only lower the inertia, and the loop ends when no customer changes group.**

**Scenario.** A pharmacist wants to know whether there are "regular small buyers" and "monthly big buyers". *What if the two groups were closer together?* A bad start could then stop in a worse solution that never repairs itself. That is why you start from several places (`n_init`) and keep the lowest inertia.

## Example 8. The silhouette of five points, by hand

Five readings on one line: three near 1 and two near 10. For every point, `a` is the mean distance to its own group and `b` the mean distance to the nearest other group.

```python
import numpy as np

X = np.array([[0.0], [1.0], [2.0], [9.0], [10.0]])
labels = np.array([0, 0, 0, 1, 1])

def silhouette(i):
    d = np.abs(X[:, 0] - X[i, 0])
    own = (labels == labels[i]) & (np.arange(len(X)) != i)
    a = d[own].mean()
    b = min(d[labels == c].mean() for c in set(labels.tolist()) if c != labels[i])
    return (b - a) / max(a, b)

for i in range(len(X)):
    print(f"point {X[i, 0]:>4}: s = {silhouette(i):.3f}")
print("mean:", round(float(np.mean([silhouette(i) for i in range(len(X))])), 3))
labels = np.array([0, 0, 1, 1, 1])          # move the point at 2 to the wrong group
print("point 2 in the wrong group:", round(silhouette(2), 3))
```

It prints:

```text
point  0.0: s = 0.842
point  1.0: s = 0.882
point  2.0: s = 0.800
point  9.0: s = 0.875
point 10.0: s = 0.889
mean: 0.858
point 2 in the wrong group: -0.8
```

The point at 0 has `a = 1.5` (distances 1 and 2) and `b = 9.5` (distances 9 and 10), so `s = (9.5 - 1.5) / 9.5 = 0.842`. All five are near 1, because the two groups are far apart. Moving the point at 2 into the wrong group gives it `s = -0.8`: it is much closer to the other group than to its own.

**Scenario.** A teammate reports one silhouette number for a whole clustering. *What if you also look at the values per point?* A few negative points show exactly which customers sit in the wrong group, or on a border between two groups, and that is more useful than the average.

## Example 9. PCA through the SVD, on weather columns

Rainfall, humidity and sunshine hours at a farm all follow one hidden factor (the rain), and a fourth column has nothing to do with them. PCA should find two stories: the weather, and the unrelated column.

```python
import numpy as np

rng = np.random.default_rng(0)
rain = rng.normal(0, 1, 200)                               # one hidden factor
X = np.column_stack([rain + rng.normal(0, 0.1, 200),       # rainfall
                     0.8 * rain + rng.normal(0, 0.1, 200), # humidity
                     -0.5 * rain + rng.normal(0, 0.1, 200),# sunshine hours
                     rng.normal(0, 1, 200)])               # an unrelated column
Xc = X - X.mean(axis=0)
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
if Vt[0][np.abs(Vt[0]).argmax()] < 0:                     # the sign is arbitrary: make the biggest entry positive
    U[:, 0], Vt[0] = -U[:, 0], -Vt[0]
print("share of variance:", (S ** 2 / (S ** 2).sum()).round(3).tolist())
print("first component:", Vt[0].round(2).tolist())
for k in (1, 2, 4):
    back = U[:, :k] * S[:k] @ Vt[:k]
    print(f"keep {k}: mean squared error {((Xc - back) ** 2).mean():.4f}")
```

It prints:

```text
share of variance: [0.693, 0.299, 0.004, 0.004]
first component: [0.72, 0.59, -0.36, 0.06]
keep 1: mean squared error 0.1937
keep 2: mean squared error 0.0050
keep 4: mean squared error 0.0000
```

The first component carries 69.3% of the variance and mixes rainfall, humidity and (with a minus sign) sunshine: it is the weather. The second carries 29.9%, and it is the unrelated column. Keeping two components reduces the reconstruction error from 0.1937 to 0.0050. The last two components are mostly noise. **Four columns, two stories.**

**Scenario.** An agritech start-up wants to send fewer numbers from each field sensor over a slow network. *What if they keep only the first component?* They lose the fourth column completely, because it is not part of the weather story. Look at the table of shares before you decide how many to keep.

## Example 10. Two runs that agree, and plain matching that says they do not

k-means gives its groups numbers, and those numbers are arbitrary. Two runs can find exactly the same groups and call them 2, 0, 1 instead of 0, 1, 2. The adjusted Rand index compares groupings, not names.

```python
from math import comb

run_a = [0, 0, 0, 1, 1, 1, 2, 2, 2]
run_b = [2, 2, 2, 0, 0, 0, 1, 1, 1]          # the same groups, other names
run_c = [0, 1, 2, 0, 1, 2, 0, 1, 2]          # a different grouping

def ari(a, b):
    pairs = {}
    for x, y in zip(a, b):
        pairs[(x, y)] = pairs.get((x, y), 0) + 1
    rows = {x: a.count(x) for x in set(a)}
    cols = {y: b.count(y) for y in set(b)}
    index = sum(comb(v, 2) for v in pairs.values())
    sa, sb = sum(comb(v, 2) for v in rows.values()), sum(comb(v, 2) for v in cols.values())
    expected = sa * sb / comb(len(a), 2)
    return (index - expected) / ((sa + sb) / 2 - expected)

for name, other in (("same groups, new names", run_b), ("different groups", run_c)):
    match = sum(x == y for x, y in zip(run_a, other)) / len(run_a)
    print(f"{name:<24} plain match {match:.2f}   ARI {ari(run_a, other):+.2f}")
```

It prints:

```text
same groups, new names   plain match 0.00   ARI +1.00
different groups         plain match 0.33   ARI -0.33
```

Plain matching says the identical groupings agree on 0% of the rows, and that a completely different grouping agrees on a third of them. The ARI says +1.00 for the same groups and -0.33 for the different grouping. Exercise E06 uses the ARI to measure stability.

**Scenario.** You rerun the customer segmentation next quarter and want to know whether the segments changed. *What if you compare label numbers?* You would report that every customer moved segment, when in fact nothing changed except the names.

## Example 11. Guess a missing rating from one hidden taste

Four viewers and five films on a streaming app. Viewers 0 and 1 like the first films; viewers 2 and 3 like the last ones. Fill each gap with the viewer's mean, then keep only the strongest direction of the SVD.

```python
import numpy as np

nan = np.nan
# 4 viewers, 5 films, ratings 1 to 5; nan = not watched
R = np.array([[5, 4, nan, 1, 1],
              [4, nan, 5, 1, 2],
              [1, 1, 2, 5, nan],
              [nan, 2, 1, 4, 5]], float)
means = np.nanmean(R, axis=1)
filled = np.where(np.isnan(R), means[:, None], R)
U, S, Vt = np.linalg.svd(filled - means[:, None], full_matrices=False)
P = U[:, :1] * S[:1] @ Vt[:1] + means[:, None]          # keep one hidden taste
for u, i in zip(*np.where(np.isnan(R))):
    print(f"viewer {u}, film {i}: first guess {means[u]:.2f}, with one taste {P[u, i]:.2f}")
```

It prints:

```text
viewer 0, film 2: first guess 2.75, with one taste 3.87
viewer 1, film 1: first guess 3.00, with one taste 3.88
viewer 2, film 4: first guess 2.25, with one taste 3.41
viewer 3, film 0: first guess 3.00, with one taste 1.96
```

The first guess for viewer 0 and film 2 is 2.75, the viewer's mean. With one hidden taste the guess rises to 3.87, because viewer 1, who has the same taste, gave that film a 5. For viewer 3 and film 0 the guess falls from 3.00 to 1.96. This is the low-rank idea of PCA used to fill gaps, as in Exercise E05.

**Scenario.** The app wants a "You may also like" row on day one. *What if you keep all the directions instead of one?* The rebuilt table equals the filled table, so every guess goes back to the viewer's mean and the row shows nothing new.
