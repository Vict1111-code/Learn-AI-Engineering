# E08. Never pay twice for the same vector, and never mix two maps

**Scenario.** A telecom company in Kampala embeds its help articles every night, and the customer queries of the day. The bill is higher than planned, and a test shows why: the same 2,000 unchanged articles are embedded again every night, and popular questions ("how do I buy data") are embedded thousands of times. Worse, after a model upgrade last month, half of the index was re-embedded with the new model and half was not, so searches quietly got worse. Lesson 2 gave the rules: cache by model, version and text; use the prefixes the model card asks for; store the model and version on every row. You build the small store that enforces them.

You need NumPy and `hashlib` from the standard library. The tests give you a fake embedding model: a function that turns each text into a fixed vector and counts how often it was called.

**Task.**

- `cache_key(model, version, kind, text)`: the SHA-256 hex digest of the four values joined with `"\n"`.
- `class EmbeddingStore(embed, model, version, batch_size=16)`:
  - `PREFIXES = {"query": "query: ", "passage": "passage: "}` (a class attribute).
  - `embed_texts(texts, kind)` returns one **normalised** NumPy vector per text, in the order given.
    - `kind` must be `"query"` or `"passage"`, otherwise raise `ValueError`.
    - Texts already in the cache (same key) are not embedded again. The others are sent to `embed` **once each**, even if a text appears twice in `texts`, in batches of at most `batch_size`, in order of first appearance. `embed(list_of_strings)` returns a list of vectors, and each string it receives is the prefix followed by the text.
    - Count the calls to `embed` in `self.calls` and the strings sent in `self.sent`.
    - A vector of length 0 raises `ValueError` (it has no direction, lesson 1 of this module).
- `truncate(vector, dims)`: keep the first `dims` numbers and normalise again (Matryoshka embeddings, lesson 2). A result of length 0 raises `ValueError`.
- `stale_rows(rows, model, version)`: `rows` are dicts `{"id", "embed_model", "embed_version"}`. Return the sorted ids whose model **or** version differs from the current one: the rows that must be re-embedded before the new index can replace the old one.

**Why this is a piece of the project.** The project's search service embeds a help centre and a stream of queries. Put this store in front of the fake embedder from the project files, and report in your write-up how many calls the cache saved on the second run.

**What if** the cache key were only the text? After the model upgrade, the cache would happily return old vectors for the new index, and you would have built exactly the mixed index you wanted to avoid, with no error anywhere. The model and its version are part of what a vector *means*.
