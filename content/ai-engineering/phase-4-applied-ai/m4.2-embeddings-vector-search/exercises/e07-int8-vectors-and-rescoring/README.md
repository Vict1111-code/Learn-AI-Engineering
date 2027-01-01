# E07. Shrink the vectors four times, then win the recall back

**Scenario.** A job board in Accra has 2 million CV chunks with 1,024-dimension embeddings. As float32 they need about 8 GB of memory, and the server has 4. Lesson 4 offered a way out: **scalar quantization** stores each number in one byte instead of four. It costs a little accuracy, so the usual pattern is to search with the small vectors, keep a few more candidates than you need, and **re-score** only those candidates with the full vectors from disk. You build all three steps and measure what they cost.

You need NumPy.

**Task.** `vectors` is a 2-D NumPy array of floats (one row per document).

- `quantize(vectors)` returns `(codes, low, scale)`:
  - per **column** (dimension): `low` is the column's minimum and `scale = (max - min) / 255`; a column whose max equals its min gets `scale` 1.0;
  - `codes = round((vectors - low) / scale)`, clipped to 0..255, as `np.uint8`.
- `dequantize(codes, low, scale)` returns the approximate float vectors: `codes * scale + low`, as float64.
- `top_k(query, matrix, k)`: the indices of the `k` rows with the largest dot product with `query`, best first, ties by lower index, as a list of Python `int`.
- `search_with_rescore(query, codes, low, scale, full, k, candidates)`: take the `top_k` of `candidates` rows using the **dequantized** vectors, then re-score only those rows with the `full` vectors and return the best `k` of them (same order rules).
- `recall(found, exact)`: the share of `exact` that is in `found`, as a float.
- `memory_bytes(n, dims)` returns `{"float32": ..., "int8": ...}`: the float32 size is `n * dims * 4`; the int8 size is `n * dims` plus the `low` and `scale` arrays, each `dims` float32 numbers.

**Why this is a piece of the project.** The project asks for a short write-up of your index settings with numbers. This is the kind of table that belongs in it: memory, recall without re-scoring, recall with re-scoring.

**What if** a single document had one huge number in one dimension, far outside the rest? That column's `scale` would grow, and every other document would squeeze into a few codes of that column, losing most of its detail there. Real libraries clip outliers (for example at a percentile) before they pick `low` and `scale`. Always measure recall after quantizing; never assume it.
