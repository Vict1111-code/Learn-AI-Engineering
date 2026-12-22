# E03. PCA through the SVD
**Scenario.** You have 30 correlated sensor columns. PCA finds a few new axes (principal components) that keep as much of the variance as possible, so you can compress, plot or de-noise.

**Task.** Implement with NumPy only (`np.linalg.svd`):

- `pca_fit(X, n_components)`: centre `X` by its column means, take the SVD `Xc = U S Vt`, and return `(mean, components, explained_variance_ratio)`. `components` has shape `(n_components, d)` (the first rows of `Vt`). **Sign rule:** flip each component so that its entry with the largest absolute value is positive. `explained_variance_ratio[j] = S[j]**2 / sum(S**2)` over *all* singular values.
- `pca_transform(X, mean, components)`: `(X - mean) @ components.T`.
- `pca_inverse(Z, mean, components)`: `Z @ components + mean`.
- `reconstruction_error(X, n_components)`: mean squared error between `X` and its rank-`n_components` reconstruction (fit, transform, inverse).

**What if** one column is measured in millimetres and the rest in metres? Its variance is a million times larger and it becomes the first component all by itself. Standardise columns first unless the units are genuinely comparable.
