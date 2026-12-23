# E02. Silhouette: how well does each point fit its cluster?
**Scenario.** There are no labels, so how do you judge a clustering? The silhouette compares, for every point, how close it is to its own cluster with how close it is to the nearest *other* cluster.

**Task.** Implement, using Euclidean distance:

- `silhouette_samples(X, labels)`: for each row `i`, let `a` be the mean distance to the *other* rows in its own cluster and `b` the smallest mean distance to the rows of any other cluster. The value is `(b - a) / max(a, b)`. If row `i` is alone in its cluster, its value is `0.0`. If every row is in one cluster, return all zeros.
- `silhouette_score(X, labels)`: the mean of `silhouette_samples`.

Values near 1 mean a point sits well inside its cluster, near 0 means on a border, negative means probably in the wrong cluster.

**What if** you pick `k` by the highest silhouette on data that has no real groups? You still get a number, often around 0.3 to 0.4, and a confident-looking "best k". Always compare with what a structureless dataset gives (lesson two).
