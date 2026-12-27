# E02. Choose the passages: rerank, drop duplicates, fit the budget

**Scenario.** Hybrid search returns 30 candidate passages for a customer's question. Only about 1,500 tokens of passages fit the prompt you can afford, several candidates are near-copies of each other (old and new versions of one policy), and sometimes nothing relevant was found at all. You write the step that decides exactly which passages the model sees.

Only the Python standard library is needed.

**Task.** A candidate is a dict `{"id", "text", "tokens"}`.

- `rerank(query, candidates, scorer)`: call `scorer(query, text)` once per candidate and return a list of `(candidate, score)`, best first, ties by `id`.
- `mmr_select(scored, similarity, k, lam)`: from the reranked list, pick up to `k` candidates one at a time. Each time, pick the one with the highest `lam * score - (1 - lam) * max_similarity_to_chosen` (0 when nothing is chosen yet), ties by `id`. `similarity(a, b)` takes two candidates. Return the chosen `(candidate, score)` pairs in the order chosen.
- `select_passages(query, candidates, scorer, similarity, budget, min_score, k=8, lam=0.7)`:
  - Rerank. If the best score is below `min_score`, return `[]` (the caller will refuse without calling the model).
  - Drop candidates scoring below `min_score`.
  - Order the rest with `mmr_select` (up to `k`).
  - Walk through that order and keep each passage whose `tokens` still fit in the remaining `budget`; skip one that does not fit and try the next.
  - Return the kept candidates' ids.

**What if** you always sent the top 8 passages, whatever their scores? For a question your documents do not answer, the model would receive 8 irrelevant passages and, trying to help, would build an answer from them. Returning `[]` lets your code refuse honestly.
