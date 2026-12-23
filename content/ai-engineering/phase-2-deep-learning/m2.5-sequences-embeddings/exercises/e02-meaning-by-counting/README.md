# E02. Meaning by counting
**Scenario.** Before you train a network, you want a baseline that needs no training loop at all. It exists, it runs in seconds, and it is often surprisingly hard to beat: count which words appear together, and compress the table.

**Task.** `C` is a square array: `C[i, j]` says how often word `j` stood near word `i`.

- `ppmi(C)`: **positive pointwise mutual information**. With `total = C.sum()`, `row = C.sum(axis=1)` and `col = C.sum(axis=0)`, each entry is `log(C[i,j] * total / (row[i] * col[j]))`. Entries that are negative, or where `C[i,j]` is 0, become 0. No warnings, also not for empty rows.
- `embed(M, dim)`: with `U, S, Vt = np.linalg.svd(M)`, return the first `dim` columns of `U`, each multiplied by the square root of its value in `S`.
- `nearest(E, i, k)`: the numbers of the `k` rows most similar to row `i` by **cosine similarity**, best first, without `i` itself. A row of zeros has a similarity of 0 to everything.
- `analogy(E, a, b, c, k=1)`: "a is to b as c is to ...?" Scale all rows to length 1, compute `E[b] - E[a] + E[c]`, and return the `k` nearest rows by cosine similarity. Never return `a`, `b` or `c`.

**What if** you used the raw counts instead of PPMI? The words "the" and "of" stand near everything, so they would be everybody's best friend. PPMI asks a better question: how much *more often* than by chance?
