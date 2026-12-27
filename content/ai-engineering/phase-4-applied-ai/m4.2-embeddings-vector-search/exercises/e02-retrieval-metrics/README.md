# E02. Score a search with a golden set

**Scenario.** The help-centre search from E01 has a golden set: 40 real customer questions, each with the articles a good search must return. Before anyone changes the model, the index or the filters, you need numbers that say whether the change helped. You write the scoring code that every later experiment in this module, and the project, will use.

Only the Python standard library is needed.

**Task.** A *run* is the list of document ids a search returned for one query, best first. *Relevant* is a dict `{doc_id: grade}` where the grade is 1 or more (higher is more useful); a document that is not in it has grade 0.

- `recall_at_k(run, relevant, k)`: share of the relevant documents found in the first `k` results. With no relevant documents, raise `ValueError` (the query cannot be scored; fix the golden set).
- `precision_at_k(run, relevant, k)`: number of relevant documents in the first `k` results, divided by `k` (not by the length of the run: a search that returns fewer results is not rewarded for it).
- `reciprocal_rank(run, relevant)`: `1 / position` of the first relevant result (positions start at 1), or 0.0.
- `ndcg_at_k(run, relevant, k)`: DCG is the sum over the first `k` results of `(2**grade - 1) / log2(position + 1)`; divide by the DCG of the best possible ordering of the relevant documents. A run is scored only once per document: if an id appears twice, the second time counts as grade 0.
- `evaluate(runs, golden, k)`: `runs` and `golden` are dicts keyed by query id. Return `{"recall", "precision", "mrr", "ndcg", "failed"}` where the first four are averages over the golden queries, and `failed` is the sorted list of query ids whose recall@k is 0. A golden query with no run counts as an empty run.

**What if** you divided precision by the number of results returned instead of by `k`? A search that returns one lucky result would score 1.0 and look better than a search that returns five good ones. The tests check this case.
