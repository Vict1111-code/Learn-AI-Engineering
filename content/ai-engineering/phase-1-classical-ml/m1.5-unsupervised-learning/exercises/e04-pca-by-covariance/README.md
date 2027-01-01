# E04. PCA from the covariance matrix

**Scenario.** A wine cooperative in the Western Cape measures five things about every batch: acidity, sugar, sulphites, alcohol and colour. The quality team wants one or two numbers per batch that summarise the five, and a manager asks a fair question: "How many numbers do we really need?" In E03 you found the components with the SVD. Here you take the other classic road, through the **covariance matrix** and its eigenvectors, and check that both roads arrive at the same place.

**Task.** NumPy only. You may use `np.linalg.eigh`, but not any PCA function.

- `covariance_matrix(X)`: centre each column by its mean and return `Xc.T @ Xc / (n - 1)`, a `(d, d)` array. Raise `ValueError` if `X` has fewer than 2 rows. Do not change the input.
- `pca_eig(X, n_components)`: return `(mean, components, variances, ratio)`.
  - Take the eigenvalues and eigenvectors of the covariance matrix and sort them from the **largest** eigenvalue to the smallest (`eigh` gives them smallest first).
  - Tiny negative eigenvalues from rounding become `0.0`.
  - `components` has shape `(n_components, d)`: one eigenvector per row (`eigh` returns them as columns). **Sign rule:** flip each row so that its entry with the largest absolute value is positive.
  - `variances` are the first `n_components` eigenvalues; `ratio[j]` is eigenvalue `j` divided by the sum of **all** eigenvalues.
- `components_for(ratios, target)`: the smallest number of components whose ratios, added from the first, reach `target` (allow a rounding tolerance of `1e-12`). If they never do, return `len(ratios)`. Raise `ValueError` unless `0 < target <= 1`.

**Why this is a piece of the project.** Part B, step 4 of the Customer Segments Audit asks for an explained-variance table and "how many components you keep". `components_for` is that decision, written down so that nobody picks a number by eye.

**What if** you forget to sort? `eigh` gives the *smallest* eigenvalue first, so your "first component" would be the direction with almost no spread: pure noise. Everything after it would look wrong, and the ratios would not add up the way you expect.

**What if** two columns are in very different units? Covariance is in squared units, so a column in kobo beats a column in naira by a factor of 10,000. Standardise first (E07 does it), or use the correlation matrix instead.

*Adapted from the 01 Edu subject [Spectral Learning, PCA from scratch](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/00-Piscines/piscine-ai/quest-03-models-and-evaluation-pipelines/spectral-learning), rewritten for this course.*
