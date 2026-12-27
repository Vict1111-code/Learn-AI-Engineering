# E01. Retrieval metrics: scoring the retriever on its own

**Scenario.** Your support assistant's answers got worse after a change to chunking. Before you blame the model, score the retriever by itself. For each test question you have the chunk ids the retriever returned, best first, and the ids a person marked as relevant. You compute the four standard ranking metrics and average them over questions.

Only the Python standard library is needed.

**Task.** In `solution.py`. `retrieved` is a list of ids, best first; `relevant` is a set of ids.

- `recall_at_k(retrieved, relevant, k)`: the share of the relevant ids that appear in the top `k`. Return `0.0` if `relevant` is empty.
- `precision_at_k(retrieved, relevant, k)`: the share of the top `k` slots that hold a relevant id. Divide by `k` even if fewer than `k` ids were returned.
- `reciprocal_rank(retrieved, relevant)`: `1 / rank` of the first relevant id (rank 1 is the top), or `0.0` if none is relevant.
- `ndcg_at_k(retrieved, relevant, k)`: with gain 1 for a relevant id and 0 otherwise, DCG is the sum over positions `i = 1..k` of `gain / log2(i + 1)`. Divide by the ideal DCG, where all relevant ids (up to `k` of them) sit at the top. Return `0.0` if `relevant` is empty.
- `evaluate(runs, k)`: `runs` is a list of `{"retrieved": [...], "relevant": [...]}`. Return `{"recall": ..., "precision": ..., "mrr": ..., "ndcg": ...}`, each the mean over runs, rounded to 3 places.

**What if** you only measured the final answers? A drop in answer quality could come from the retriever, the prompt or the model. With these numbers you know which component moved.
