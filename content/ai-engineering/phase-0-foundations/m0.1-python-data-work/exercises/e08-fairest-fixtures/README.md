# E08. The fairest first round

**Scenario.** A youth football league in Kaduna has an even number of teams, and the organiser wants the first round to be exciting: no 7-1 thrashings. A simple model gives every team a strength number, and the expected goal difference between two teams is the difference of their strengths. The most exciting first round is the pairing that makes the **sum of squared differences** as small as possible.

**Task.** In `solution.py` write two functions.

1. `gap_matrix(strength) -> np.ndarray`. For a 1-D array of `n` strengths, return the `(n, n)` array whose entry `[i, j]` is `strength[i] - strength[j]`. Use broadcasting, not a loop.
2. `best_pairs(gaps) -> list[tuple[int, int]]`. `gaps` is a square `(n, n)` array (it may come from `gap_matrix`, or from any model). Pair every team with exactly one other team so that the sum of `gaps[i, j] ** 2` over the chosen pairs is as small as possible, where each pair is written `(i, j)` with `i < j`. Return the pairs sorted by their first team. `n` must be even and at least 2, otherwise raise `ValueError`. It must finish quickly for up to 12 teams.

**Hint.** Do not try every ordering of the teams: 12 teams have 479,001,600 orderings. Take the lowest-numbered team that has no partner yet, try each possible partner for it, and solve the rest in the same way. For 12 teams that is only 10,395 pairings.

**Why this is a piece of the project.** Not this one: it trains broadcasting and careful search. But the same shape of thinking, "build the whole table of differences in one step, then choose", comes back when you compare every product with every branch in the sales report.

**What if** you pair the teams greedily, always taking the two closest teams first? Sometimes that leaves the last two teams far apart, and the round ends with one thrashing. The tests contain such a case.

**What if** the model's table is not symmetric (team A at home against B is not the same as B at home against A)? Your function only reads `gaps[i, j]` with `i < j`, so it still works; it treats the lower-numbered team as the home side.

*Adapted from the 01 Edu subject [NumPy, exercise 9](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/numpy), rewritten for this course.*
