# E08. A semantic cache, and the threshold that keeps it honest

**Scenario.** Kora's exact-match cache (exercise 3) only helps when customers type the same words. "How long is a refund?" and "how many days for my refund" are the same question in different words, so the team tries a **semantic cache**: embed the question, and reuse a stored answer when an old question is close enough. Close enough is a threshold on cosine similarity. Set it too low and "How do I cancel my order?" gets the answer to "How do I *not* cancel my order?". So before trusting it, Amaka labels 200 pairs of real questions as "same meaning" or not, and you pick the threshold from her labels.

You need `numpy`.

**Task.** In `solution.py`.

- `cosine(a, b)`: the cosine similarity of two vectors (lists or numpy arrays) as a Python `float`; `0.0` if either has length zero.
- A class `SemanticCache(threshold)`:
  - `add(tenant, vector, answer)` stores an entry.
  - `lookup(tenant, vector)` returns the answer of the **most similar** entry of the **same tenant** whose similarity is at least `threshold`, or `None`. Another tenant's entries never count, however close.
- `evaluate(pairs, threshold)`: `pairs` is a list of `(similarity, same_meaning)`. A pair is a **hit** if its similarity is at least the threshold; a hit is **wrong** if `same_meaning` is `False`. Return `{"hits", "wrong_hits", "hit_rate", "wrong_hit_rate"}`, where `hit_rate` is hits divided by all pairs and `wrong_hit_rate` is wrong hits divided by hits, both rounded to 3 places (`0.0` when there is nothing to divide by).
- `safest_threshold(pairs, thresholds, max_wrong=0.02)`: of the given thresholds, the one with the **highest hit rate** among those that have at least one hit and a wrong-hit rate of at most `max_wrong`. On a tie, the lower threshold. `None` if no threshold qualifies.

**Why this is a piece of the project.** Lesson 4 says to use a semantic cache only where a wrong reuse is harmless, and only after you have measured wrong hits on a labelled sample. This exercise is that measurement. In the project you would put it behind the exact cache, for the FAQ route only.

**What if** you chose the threshold with the best hit rate and ignored wrong hits? The cache would look like a great saving in the dashboard while quietly giving some customers the answer to a different question. A wrong answer served fast is worse than a right answer served slowly.

**What if** the embedding model changes? Similarities move, and a threshold tuned on the old model means nothing. Store the embedding model's name with each entry, clear the cache when it changes, and run this evaluation again.
