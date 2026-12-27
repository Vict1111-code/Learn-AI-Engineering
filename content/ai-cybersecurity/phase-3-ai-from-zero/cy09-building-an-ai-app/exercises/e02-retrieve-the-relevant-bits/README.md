# E02. Retrieve the relevant bits

**Scenario.** Given a question, you pick the chunks most likely to help (lesson 2). A real system compares meaning with embeddings; a simple, honest version scores by how many of the question's words a chunk contains.

**Task.** Write `retrieve(query, chunks, k)`.

- Lower-case and split `query` into a set of words.
- Score each chunk by how many distinct query words it contains (case-insensitive).
- Return the top `k` chunks, highest score first. Break ties by original order (a chunk earlier in `chunks` wins).
- Never return more than `k`, nor more than there are chunks.

**Hints.** `q = set(query.lower().split())`. For a chunk, the score is `len(q & set(chunk.lower().split()))`. Sort by `(-score, original_index)` so higher scores come first and ties keep input order; `chunks.index(c)` or `enumerate` gives the index.

**What if** you forgot the tie-break and sorted by score alone? Chunks with equal scores could come back in any order, so your app's answer would change run to run for no reason. Deterministic retrieval is debuggable retrieval.

**This is a piece of the project.** Retrieval feeds the prompt; it ranks by relevance and never judges trust.
