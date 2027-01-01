---
id: c02
title: Choosing k and judging clusters
minutes: 60
---

## In plain words

A tailor has to decide how many shirt sizes to sew. Two sizes fit badly; twenty sizes fit everyone, but no shop can stock them. So the tailor asks: does each customer fit their own size much better than the next one? Would the same sizes come out with a different hundred customers? And would random customers look just as neatly sized? Remember: the number of groups is a choice you defend with evidence, and you always compare with data that has no groups at all.

## Concept

With labels you can score a model against the truth. With clustering there is usually no truth, so "how many clusters?" and "is this clustering any good?" need indirect evidence. This lesson gives you four pieces of evidence (the elbow in inertia, the silhouette score, stability under resampling and usefulness to the business) and one discipline: always run the same checks on **data with no structure at all**, so you know what a meaningless result looks like.

## Deep dive

**Inertia always falls.** Adding clusters can only lower inertia, so "lowest inertia" always picks the largest `k`. The **elbow method** looks for the `k` where the drop slows sharply. It is a hint, and on messy data the elbow is often not clear.

**Silhouette.** For each row, compare how close it is to its own cluster (`a`) with how close it is to the nearest other cluster (`b`): `(b - a) / max(a, b)`. The average over all rows is the silhouette score, between -1 and 1. As a rough rule of thumb, above about 0.5 suggests clear structure, 0.25 to 0.5 weak structure and below that little; treat these bands as habits, not laws. You write it in Exercise E02. It costs about `n^2` distance computations, so on large data score a random sample.

**Stability.** Cluster a bootstrap resample, assign the original rows to those clusters, and compare with the full-data clustering using the adjusted Rand index. Real structure survives resampling. A `k` that splits a group in two arbitrary halves does not, because the split moves from run to run.

**Compare with structureless data.** Generate data of the same size and range with no groups (for example uniform noise) and compute the same numbers. If your real data's silhouette is not clearly higher than the noise baseline, the clusters may be an artefact of the algorithm.

**Business usefulness.** A clustering with `k=5` that a team can act on can beat a statistically tidier `k=3` that nobody can use. Decide how the groups will be used (different offers, different support routes) and let that bound `k`.

**Combine the evidence.** No single number is trusted: look for the `k` where inertia bends, silhouette peaks, stability is high and the groups make sense.

## Technical example

```python
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score

rng = np.random.default_rng(1)
centers = np.array([[0, 0], [6, 0], [0, 6], [6, 6]], float)
X = np.vstack([c + rng.normal(scale=1.0, size=(150, 2)) for c in centers])      # 4 real groups
U = rng.uniform(-3, 9, size=(600, 2))                                            # no groups at all

def sweep(data, label):
    print(label)
    for k in range(2, 8):
        km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(data)
        print(f"  k={k}  inertia {km.inertia_:8.1f}  silhouette {silhouette_score(data, km.labels_):.3f}")

sweep(X, "four real groups")
sweep(U, "uniform noise, no groups")

def stability(data, k, reps=20):
    base = KMeans(n_clusters=k, n_init=10, random_state=0).fit(data)
    r = np.random.default_rng(5)
    scores = []
    for _ in range(reps):
        idx = r.integers(0, len(data), len(data))
        m = KMeans(n_clusters=k, n_init=10, random_state=0).fit(data[idx])
        scores.append(adjusted_rand_score(base.labels_, m.predict(data)))
    return float(np.mean(scores))

print("stability (mean ARI vs full-data clustering)")
for k in (4, 7):
    print(f"  four real groups, k={k}: {stability(X, k):.3f}")
print(f"  uniform noise,   k=4: {stability(U, 4):.3f}")
```

Running it prints:

```text
four real groups
  k=2  inertia   6432.0  silhouette 0.469
  k=3  inertia   3705.6  silhouette 0.533
  k=4  inertia   1169.3  silhouette 0.676
  k=5  inertia   1030.3  silhouette 0.594
  k=6  inertia    921.6  silhouette 0.502
  k=7  inertia    824.7  silhouette 0.419
uniform noise, no groups
  k=2  inertia   8581.4  silhouette 0.367
  k=3  inertia   5481.7  silhouette 0.383
  k=4  inertia   3690.4  silhouette 0.387
  k=5  inertia   3079.8  silhouette 0.369
  k=6  inertia   2554.5  silhouette 0.370
  k=7  inertia   2121.1  silhouette 0.367
stability (mean ARI vs full-data clustering)
  four real groups, k=4: 0.998
  four real groups, k=7: 0.800
  uniform noise,   k=4: 0.850
```

For the four real groups, inertia drops from 3705.6 at `k=3` to 1169.3 at `k=4` and then only creeps down (1030.3 at `k=5`), a clear elbow, and silhouette peaks at `k=4` with 0.676. Stability at `k=4` is 0.998; forcing `k=7` drops it to 0.800 because the extra clusters cut real groups at arbitrary places. Now the warning. On uniform noise with no groups, silhouette is never below 0.367 and even peaks at `k=4` with 0.387, so a rule that says "pick the `k` with the highest silhouette" happily reports a best `k` for nothing. Stability at `k=4` on noise is 0.850, fairly high, because a square cut into quadrants is reproducible. That is why stability alone is not proof of structure. Compared with noise, the real data's silhouette (0.676 against 0.387) is what shows the structure is genuine.

## Real-life scenario

An analyst reports "the best number of customer segments is 6" because six had the top silhouette, 0.31, but never ran the check on shuffled data. What if the noise baseline for that dataset is also around 0.3? The segments would be an artefact, and the business would build six product lines on them. A second analyst reruns the check, finds the real score barely beats the baseline, tests stability, and recommends starting with two broad groups and revisiting when more data arrives.

## Common mistakes

- Picking `k` from inertia alone.
- Treating the highest silhouette as proof that clusters exist.
- Skipping a structureless baseline.
- Reporting stability from a single run.
- Choosing `k` without asking how the groups will be used.

## Check yourself

1. Why can inertia never tell you the best `k` on its own?
2. In the table, silhouette on noise peaks at `k=4`. What does that tell you about using the peak as a decision rule?
3. Why is stability on uniform noise at `k=4` not zero?
4. What if your real data's best silhouette is 0.40 and the noise baseline is 0.39? What do you report?
