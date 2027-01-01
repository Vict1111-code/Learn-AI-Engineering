---
id: c03
title: "PCA: fewer columns, most of the information"
minutes: 55
---

## In plain words

Think of photographing a long market stall. From the front you see almost everything; from the side you only see the end. PCA looks for the front view of your data: the direction in which the rows spread out most, then the next best direction at a right angle to it. Columns that move together, like rainfall and humidity, tell one story, so a few views can keep most of what the data says. A column written in bigger units looks more spread out only because of its units. Remember: put the columns on the same scale first, and always say how much of the spread you kept.

## Concept

When many columns move together, you do not really have that many independent pieces of information. **Principal component analysis (PCA)** finds new axes, called principal components, that are combinations of the original columns. The first axis points in the direction where the data varies most, the second in the direction of most remaining variation at right angles to the first, and so on. Keeping the first few gives a compact summary you can plot, feed to another model, or use to remove noise. This lesson builds PCA from the singular value decomposition, shows what "explained variance" means, and explains when PCA helps and when it quietly misleads.

## Deep dive

**Centre first.** Subtract each column's mean. PCA describes variation around the centre.

**The SVD does the work.** Write the centred data as `Xc = U S Vt`. The rows of `Vt` are the principal components (unit-length directions, all at right angles). The squared singular values `S**2` are proportional to the variance along each component. The projection of the data onto the first `k` components is `Xc @ Vt[:k].T`. You implement this in Exercise E03, and each of the pieces (components, scores, reconstruction) falls out of one SVD call.

**Explained variance ratio.** `S[j]**2 / sum(S**2)` is the share of total variance carried by component `j`. A **scree** table of these ratios shows how many components matter: a few large values followed by a flat tail means the data is nearly low-dimensional.

**Reconstruction.** Mapping the scores back to the original space with `scores @ components + mean` gives the best rank-`k` approximation of the data in the least-squares sense. The error you pay for dropping components is exactly the variance they carried.

**Scale and units.** PCA chases variance, so a column in millimetres beside columns in metres takes over the first component. Standardise columns unless their units are truly comparable.

**Fit on training data only.** PCA learns a mean and a set of directions from data. If you fit it on all rows before splitting, the test rows have influenced the transformation, which is a quiet leak. Put it inside a Pipeline and fit it with the training fold only (Module 1.1).

**Limits.** PCA is linear, so curved structure is missed. Components are blends of many columns, which makes them harder to explain to a non-technical reader. High variance is not the same as high predictive value: a low-variance direction can be the one that separates your classes.

## Technical example

```python
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(2)
n = 1000
latent = rng.normal(size=(n, 3)) * [4.0, 2.5, 1.5]            # 3 hidden factors
W = rng.normal(size=(3, 20))
X = latent @ W + rng.normal(scale=0.5, size=(n, 20))          # 20 observed columns

p = PCA().fit(X)
ratio = p.explained_variance_ratio_
print("first 5 explained variance ratios:", np.round(ratio[:5], 3))
print("cumulative at 3 components:", round(float(ratio[:3].sum()), 3), "  at 5:", round(float(ratio[:5].sum()), 3))

for k in (1, 3, 5, 20):
    q = PCA(n_components=k).fit(X)
    err = float(np.mean((X - q.inverse_transform(q.transform(X))) ** 2))
    print(f"k={k:<3} reconstruction MSE {err:.4f}")

X2 = X.copy()
X2[:, 0] = X2[:, 0] * 1000                                     # same quantity, measured in smaller units
print("share of variance in first component, raw units after rescaling one column:",
      round(float(PCA().fit(X2).explained_variance_ratio_[0]), 3))
Xs = StandardScaler().fit_transform(X2)
print("same data standardised:", round(float(PCA().fit(Xs).explained_variance_ratio_[0]), 3))
```

Running it prints:

```text
first 5 explained variance ratios: [0.719 0.176 0.096 0.001 0.001]
cumulative at 3 components: 0.99   at 5: 0.992
k=1   reconstruction MSE 6.2615
k=3   reconstruction MSE 0.2120
k=5   reconstruction MSE 0.1813
k=20  reconstruction MSE 0.0000
share of variance in first component, raw units after rescaling one column: 1.0
same data standardised: 0.494
```

The 20 observed columns are built from only 3 hidden factors plus noise, and PCA sees it: the first three components carry 99% of the variance (0.719, 0.176 and 0.096) and the next two add almost nothing (0.001 each). Reconstruction error falls from 6.2615 with one component to 0.2120 with three, and then barely moves (0.1813 at five), because what is left is the noise. As a check, the noise has standard deviation 0.5, so a variance of 0.25 per column, and with 3 of the 20 directions kept the leftover is about 0.25 times 17/20, which is 0.2125, matching the 0.2120. At 20 components the reconstruction is exact. The last two lines show the scale trap: after one column is multiplied by 1,000 (the same quantity in smaller units), the first component claims all of the variance (1.0) and says nothing about the structure. Standardising brings it back to 0.494.

## Real-life scenario

A factory has 300 vibration sensors and wants a model that predicts bearing failure. An engineer reduces the 300 columns to 12 principal components and trains on those, and everything looks great. What if the PCA was fitted on all rows before the train and test split? The test rows influenced the components, so the test score is slightly optimistic. Moving the PCA into the pipeline, fitted on training rows only, gives an honest number. The team also keeps a table of the largest loadings per component so that maintenance staff can see which sensors matter.

## Common mistakes

- Skipping standardisation when units differ.
- Fitting PCA on all data before the split.
- Assuming the top components are the most predictive.
- Choosing the number of components without looking at the explained-variance table.
- Interpreting a component as a single real-world factor.
- Using PCA on data whose structure is curved or categorical.

## Check yourself

1. Why does the reconstruction error fall from 6.2615 to 0.2120 by three components and then barely improve?
2. What if a column is rescaled from metres to millimetres? What happens to the first component and why?
3. How do you decide how many components to keep for a model, and how do you check you chose well?
4. Why is fitting PCA on the full dataset before splitting a leak, even though it uses no labels?
