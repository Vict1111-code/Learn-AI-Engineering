# E03. Build an IVF index and measure what it misses

**Scenario.** The help centre has grown to tens of thousands of articles in many languages, and exact search in pure Python is getting slow. You build the simplest approximate index, IVF from lesson 4, and you measure how much recall it loses compared with exact search for each setting of `nprobe`. Then you can choose a setting with numbers instead of a guess.

Only the Python standard library is needed. Use squared Euclidean distance everywhere (smaller is closer).

**Task.**

- `kmeans(vectors, k, iterations, seed)`: start from `k` distinct vectors picked with `random.Random(seed).sample(range(len(vectors)), k)`, in that order. Each iteration assigns every vector to its nearest centre (ties go to the lower centre number) and moves each centre to the mean of its vectors; a centre with no vectors stays where it is. Return the list of centres.
- `class IVFIndex(n_lists, seed=0, iterations=10)`:
  - `build(ids, vectors)`: learn the centres with `kmeans`, and put each id in the list of its nearest centre.
  - `search(query, k, nprobe)`: look only in the `nprobe` lists whose centres are nearest the query, return the `k` nearest ids (ties by id), and set `self.last_scanned` to the number of vectors compared.
- `exact_search(ids, vectors, query, k)`: compare with every vector; same tie rule.
- `recall_vs_exact(index, ids, vectors, queries, k, nprobe)`: the average over queries of `|approx ∩ exact| / k`.

**What if** you only ever measured recall on your golden set? Low recall could come from the embeddings or from the index, and you could not tell which. Recall against exact search isolates what the index loses. The tests check that `nprobe = n_lists` gives exactly the exact results, and that recall grows with `nprobe`.
