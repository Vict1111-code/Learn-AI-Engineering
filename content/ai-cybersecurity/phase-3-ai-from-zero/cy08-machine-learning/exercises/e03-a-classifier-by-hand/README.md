# E03. A classifier by hand

**Scenario.** You build the nearest-centroid classifier from lesson 2, so there is no magic left in the word "model". Fit learns one centre per class; predict gives each point the nearest centre's label.

**Task.** Using NumPy, write two functions.

- `fit(X, y)` returns `(labels, centres)`: `labels` is the sorted unique labels, `centres[i]` is the mean of the rows of `X` whose label is `labels[i]`.
- `predict(X, labels, centres)` returns a NumPy array of predicted labels, one per row of `X`, each the label of the **nearest** centre by straight-line (Euclidean) distance.

**Hints.** `np.unique(y)` gives sorted labels. `X[y == c].mean(axis=0)` is a class centre. For distances, `np.linalg.norm(X[:, None, :] - centres[None, :, :], axis=2)` gives a row-by-centre distance table; `.argmin(axis=1)` picks the nearest, and index into `labels`.

**What if** you picked the *farthest* centre instead of the nearest? Every point would get the wrong class, and on two clean blobs your accuracy would be zero. Nearest is the whole idea.

**This is a piece of the project.** This is the model you train, measure and then try to fool.
