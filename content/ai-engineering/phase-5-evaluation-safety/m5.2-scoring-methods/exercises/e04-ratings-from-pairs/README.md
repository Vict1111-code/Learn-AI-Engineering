# E04. Ratings from pairs: Elo and Bradley–Terry

**Scenario.** Over a week, a pairwise judge compared four prompt versions on random inputs, two at a time. You turn the list of matches into ratings so the team can see which prompt is strongest, and compare an order-dependent rating (Elo) with one fitted to all results at once (Bradley–Terry).

A match is a tuple `(a, b, score_a)` where `score_a` is `1` if `a` won, `0` if `b` won and `0.5` for a tie. Only the Python standard library is needed.

**Task.** In `solution.py`:

- `expected(r_a, r_b)`: the Elo expected score of `a`, `1 / (1 + 10 ** ((r_b - r_a) / 400))`.
- `elo(matches, k=32, start=1000)`: process matches in order; each system starts at `start` when first seen; after a match `a` gains `k * (score_a - expected_a)` and `b` changes by the opposite amount. Return a dict of ratings rounded to 1 place.
- `bradley_terry(matches, iterations=500)`: fit strengths with the standard update: for each system `i`, `w_i` is its total wins (a tie counts 0.5 to each side), and the new strength is `w_i / sum over its matches of 1 / (p_i + p_j)` (one term per match, using the current strengths). Start every strength at 1.0. After each full update, rescale so the strengths sum to the number of systems. Return a dict rounded to 3 places. Raise `ValueError` if any system has no wins at all (its strength would go to zero).
- `win_probability(strengths, a, b)`: `p_a / (p_a + p_b)`, rounded to 3 places.
- `ranking(ratings)`: system names sorted from highest rating to lowest, ties broken by name.

**What if** you replay the same matches in a different order? Elo ratings change; Bradley–Terry strengths do not. That is why public leaderboards moved to Bradley–Terry.
