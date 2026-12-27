# E01. Find the closest help articles, and the duplicates

**Scenario.** A delivery company's help centre has a few hundred articles, each with an embedding. You write the small search core that the rest of the module builds on: normalise vectors once, find the top *k* for a query, and spot near-duplicate articles that make search results look repetitive.

Only the Python standard library is needed. Vectors are plain lists of floats.

**Task.**

- `normalize(v)`: return `v` divided by its length. A vector of all zeros raises `ValueError` (it has no direction).
- `cosine(a, b)`: cosine similarity. Vectors of different lengths raise `ValueError`.
- `class Index`:
  - `add(doc_id, vector, model)`: store the **normalised** vector. Every vector in one index must come from the same model: a different `model` raises `ValueError`, and so does a different length. Adding an id again replaces its vector.
  - `search(query, k)`: return up to `k` pairs `(doc_id, score)`, best first, where the score is the cosine similarity. Equal scores are ordered by `doc_id` so results are repeatable. The query does not need to be normalised.
  - `duplicates(threshold)`: return every pair `(id_a, id_b)` with `id_a < id_b` and similarity **at or above** `threshold`, sorted.
  - `len(index)` gives the number of stored documents.

**What if** you skipped `normalize` in `add` and searched with the raw dot product? Long articles, whose vectors happen to be longer, would win every search. One of the tests checks for exactly that.
