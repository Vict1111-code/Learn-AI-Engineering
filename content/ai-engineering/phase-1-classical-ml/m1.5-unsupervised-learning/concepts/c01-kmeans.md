---
id: c01
title: "k-means: grouping without labels"
minutes: 55
---

## In plain words

A new bus park has to place three ticket booths so that passengers walk as little as possible. The manager puts the booths down anywhere, sends every passenger to the nearest booth, and then moves each booth to the middle of its own crowd. This repeats until no passenger changes booth. If one direction is measured in metres and the other in kilometres, the booths end up in silly places, and a bad first placement can also get stuck. Remember: the groups you get depend on the columns, their scale and the start, so scale first and try several starts.

## Concept

**Clustering** groups rows so that rows in the same group are alike and rows in different groups are not, with no labels telling you the right answer. **k-means** is the workhorse: you choose `k`, and it finds `k` centres so that the total squared distance from each row to its nearest centre is as small as possible. It is fast, simple and often useful, and it is also easy to misuse. This lesson covers how it works, the three things that break it (scale, initialisation, shape), and how to treat its output as a hypothesis rather than a fact.

## Deep dive

**The algorithm.** (1) Pick `k` starting centres. (2) Assign every row to its nearest centre. (3) Move each centre to the mean of the rows assigned to it. Repeat steps 2 and 3 until no row changes group. Each round can only lower the objective, which is called **inertia** (the sum of squared distances to the assigned centres), so the loop always ends. You write the whole thing in Exercise E01. One detail: if a centre ends up with no rows, keep it where it was rather than crashing.

**Initialisation matters.** The algorithm stops at a *local* minimum, and which one depends on the starting centres. **k-means++** picks the first centre at random and each next centre with probability proportional to its squared distance from the nearest centre already chosen, which spreads the starts out. Running the whole algorithm several times from different starts (`n_init`) and keeping the lowest inertia is the standard remedy.

**Scale decides the answer.** k-means uses straight-line distance, so a column measured in dollars outweighs a column measured in years. Standardise columns (mean 0, standard deviation 1) before clustering unless the units are genuinely comparable. This is the most common way people get meaningless clusters.

**What it assumes.** Clusters that are roughly round, of similar spread and similar size, in the space you gave it. It struggles with long thin shapes, rings, very different cluster sizes and heavy outliers, because an outlier drags a mean towards itself. If the shape is wrong, try another method (hierarchical, DBSCAN, Gaussian mixtures), or transform the features first.

**Choosing the columns is choosing the answer.** Clusters reflect the columns you feed in. Adding an irrelevant but high-variance column can erase the real structure.

**It is not prediction.** Clusters are descriptions of this dataset. To check whether they mean anything, see whether they are stable on new data, whether the groups behave differently on something you care about, and whether a person can describe each group in a sentence. When you *do* have hidden true labels (in a teaching dataset), the **adjusted Rand index** (ARI) measures agreement: 1 is perfect, about 0 is no better than chance.

## Technical example

```python
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import adjusted_rand_score

rng = np.random.default_rng(0)
n = 900
segment = rng.integers(0, 3, n)                       # three hidden customer segments
age_mean = np.array([25, 40, 55])[segment]
visits_mean = np.array([12, 4, 8])[segment]
age = rng.normal(age_mean, 4)
visits = rng.normal(visits_mean, 1.5)
income = rng.normal(55000, 18000, n)                   # unrelated to the segments, but huge in scale
X = np.column_stack([age, visits, income])

for name, Z in (("raw", X), ("scaled", StandardScaler().fit_transform(X))):
    labels = KMeans(n_clusters=3, n_init=10, random_state=0).fit_predict(Z)
    print(f"{name:<7} agreement with hidden segments (ARI): {adjusted_rand_score(segment, labels):.3f}")

Z = StandardScaler().fit_transform(X[:, :2])           # the two columns that carry the segments
for n_init in (1, 10):
    inertias = [KMeans(n_clusters=3, n_init=n_init, init="random", random_state=s).fit(Z).inertia_ for s in range(20)]
    print(f"n_init={n_init:<3} inertia over 20 seeds: min {min(inertias):.1f}  max {max(inertias):.1f}")
```

Running it prints:

```text
raw     agreement with hidden segments (ARI): -0.001
scaled  agreement with hidden segments (ARI): 0.963
n_init=1   inertia over 20 seeds: min 254.7  max 633.4
n_init=10  inertia over 20 seeds: min 254.7  max 254.7
```

The data has three hidden customer segments that differ in age and monthly visits, plus an `income` column that has nothing to do with the segments but is measured in the tens of thousands. On the raw columns, k-means agrees with the hidden segments no better than chance (ARI -0.001): income's huge numbers dominate every distance, so it carved the customers into income bands. After standardising, the ARI is 0.963 and the segments are recovered almost perfectly. The second half shows initialisation. With a single random start the final inertia varied between 254.7 and 633.4 across 20 seeds, so some runs were stuck in a clearly worse solution, while `n_init=10` returned 254.7 every time.

## Real-life scenario

A marketing team clusters 200,000 customers on age, visits, basket size and yearly spend, runs it once, and builds three campaigns on the output. What if they never standardised? The groups would simply be spend bands, which they could have drawn with a ruler, and the campaigns would target the wrong thing. After rerunning with scaled columns and several starts, they check that each group has a sentence-length description and that the groups respond differently in a small A/B test before spending the budget.

## Common mistakes

- Clustering unscaled columns.
- Running once from one random start and trusting it.
- Treating `k` as known when it is a choice (lesson two).
- Reading clusters as natural categories instead of one possible summary.
- Letting an identifier or an irrelevant high-variance column into the features.
- Forgetting that outliers drag the centres.

## Check yourself

1. Why does each assign and update round never increase inertia?
2. What if one column is in cents and another in years? What will the clusters mostly describe?
3. Why does k-means++ usually beat picking `k` random rows?
4. A colleague says "the model found five customer types." What would you check before you agree?
