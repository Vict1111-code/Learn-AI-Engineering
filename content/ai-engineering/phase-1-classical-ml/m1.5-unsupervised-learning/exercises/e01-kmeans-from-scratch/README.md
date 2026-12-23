# E01. k-means from scratch
**Scenario.** A shop wants to group 5,000 customers by behaviour without any labels. k-means repeats two steps: assign every point to its nearest centre, then move each centre to the mean of its points. It stops when nothing changes.

**Task.** Implement:

- `kmeanspp_init(X, k, seed)`: `rng = np.random.default_rng(seed)`. Choose the first centre as row `rng.integers(len(X))`. For each next centre compute every row's squared distance to its nearest chosen centre and pick a row with `rng.choice(len(X), p=d2 / d2.sum())`. Return a `(k, d)` float array. (If all distances are 0, pick uniformly.)
- `assign(X, centers)`: label of the nearest centre for every row (Euclidean; ties to the lower index).
- `update_centers(X, labels, centers)`: the mean of each cluster's rows; **an empty cluster keeps its old centre**.
- `inertia(X, labels, centers)`: sum of squared distances from each row to its centre.
- `kmeans(X, k, seed=0, max_iter=100)`: init with `kmeanspp_init`, then loop assign/update until the labels stop changing or `max_iter`; return `(centers, labels, inertia)`.

**What if** the features have very different scales (income in dollars, age in years)? Distance is dominated by income, so the clusters are really income bands. Lesson one shows the effect; scale first.
