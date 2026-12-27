# E04. Compare two models fairly
**Scenario.** You asked two open models the same 10 questions. Model B got 5 right, model A got 1. Your team lead wants to switch to B tomorrow. Before you agree, you ask the question every comparison needs: with only 10 questions, could this difference be luck? You write the tools that answer it.

Only NumPy is needed. A result is a list of booleans, one per question, in the same order for both models.

**Task.**

- `accuracy(results)`: the share of `True`. Raise `ValueError` for an empty list.
- `paired_counts(a, b)`: a dictionary with `both`, `only_a`, `only_b` and `neither`. Raise `ValueError` if the two lists have different lengths.
- `sign_test_p(only_a, only_b)`: only the questions where the two models **disagree** tell you anything about which one is better. If both were equally good, each of those would go to A or B like a fair coin. Return the two-sided exact p-value: `2 · P(X ≤ min(only_a, only_b))` for a binomial with `n = only_a + only_b` and `p = 0.5`, but at most 1. With no disagreements, return 1.0.
- `bootstrap_interval(a, b, n=10000, seed=0, level=0.95)`: an interval for `accuracy(b) − accuracy(a)`. Draw `n` new sets of questions with replacement, using `np.random.default_rng(seed).integers(0, len(a), size=(n, len(a)))`, and use the **same** questions for both models in each set. Returns `(low, high)`, the percentiles `(1 − level) / 2` and `1 − (1 − level) / 2` with `np.percentile`.

**What if** you had drawn the questions for model A and model B separately in the bootstrap? Then a hard question could land in A's set and an easy one in B's, and the noise from the questions would hide the difference between the models. Pairing removes it. That is why both models must answer the same questions.
