# E08. Is the new pipeline really better, or just lucky?

**Scenario.** A microfinance bank's policy assistant has a golden set of 40 questions. Pipeline A is what runs today. Pipeline B adds a reranker, and its MRR is 0.04 higher. The product owner asks: "Is that real, or would it vanish with another 40 questions?" With a small golden set, a difference of a few points can be luck. Lesson 5 says to measure retrieval on a golden set; this exercise adds the next honest step: compare the two runs **question by question**, and put an interval around the difference with a bootstrap.

You need NumPy.

**Task.** `golden` maps question ids to the set of relevant passage ids. A run maps question ids to the list of passage ids it returned, best first.

- `reciprocal_rank(ranking, relevant)`: `1 / position` of the first relevant id (positions from 1), or `0.0`.
- `paired_scores(golden, run_a, run_b)`: for every question of `golden`, **sorted by id**, the pair `(rr_a, rr_b)`. A question missing from a run counts as `0.0` for that run (it returned nothing). Return a list of pairs.
- `compare(pairs)`: return `{"wins", "losses", "ties", "mean_diff"}`: how many questions B scored higher, lower and the same as A, and the mean of `rr_b - rr_a` (0.0 for no pairs).
- `bootstrap_interval(pairs, n_boot=2000, seed=0, level=0.95)`: make `diffs = rr_b - rr_a` as a NumPy array. With `rng = np.random.default_rng(seed)`, draw `idx = rng.integers(0, len(diffs), size=(n_boot, len(diffs)))`, take the mean of `diffs[idx]` along each row, and return the `(low, high)` percentiles at `(1 - level) / 2` and `1 - (1 - level) / 2` (times 100, with `np.percentile`), as Python floats. With no pairs, raise `ValueError`.
- `verdict(low, high)`: `"B is better"` if `low > 0`, `"A is better"` if `high < 0`, otherwise `"no clear difference"`.

**Why this is a piece of the project.** The project asks you to improve the pipeline one step at a time and show each step's effect. A table with an interval next to each change is what lets a reviewer trust that the steps helped.

**What if** you reported only the averages? "MRR went from 0.71 to 0.75" sounds like progress. If the interval is from −0.03 to +0.11, the honest sentence is "we cannot tell yet", and the right next step is more golden questions, not a launch announcement.
