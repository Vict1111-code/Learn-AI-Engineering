# E07. A pairwise win rate, ties and an honest interval

**Scenario.** The team compared the old answer style (A) with a new, shorter one (B) on 60 support questions, with a pairwise judge that already ran each pair in both orders (E03). The verdicts are `"A"`, `"B"` or `"tie"`. The product manager asks one question: "Is B better?" You turn the verdicts into a win rate where a tie counts as half a win, put a bootstrap interval around it, and answer with one of three sentences.

Only the Python standard library is needed (`random`).

**Task.** In `solution.py`. `verdicts` is a list of `"A"`, `"B"` and `"tie"`.

- `counts(verdicts)`: `{"A": ..., "B": ..., "tie": ...}` (all three keys). Raise `ValueError` for any other verdict.
- `win_rate(verdicts)`: B's win rate, `(B wins + 0.5 × ties) / all verdicts`, rounded to 4 places. Raise `ValueError` for an empty list or an unknown verdict.
- `bootstrap_interval(verdicts, rounds=1000, seed=0)`: turn verdicts into points (`B` 1, `tie` 0.5, `A` 0). With one `rng = random.Random(seed)`, repeat `rounds` times: draw `n` points with `points[rng.randrange(n)]` (with replacement, `n` the number of verdicts) and take their mean. Sort the means and return `(low, high)`, the values at positions `int(0.025 * rounds)` and `int(0.975 * rounds) - 1`, rounded to 4 places. Same errors.
- `decide(verdicts, rounds=1000, seed=0)`: `"B better"` if `low > 0.5`, `"A better"` if `high < 0.5`, otherwise `"no clear winner"`.

**Why this is a piece of the project.** The project's report has a comparison section. A win rate without an interval invites people to read 52 percent as a victory.

**What if** you drop the ties instead of counting them half? 26 wins, 24 losses and 10 ties becomes 52 percent of 50, and the ten questions where the judge saw no difference vanish from the story. Counting ties half keeps every question in the denominator.

**What if** most verdicts are ties? The win rate sits near 0.5 and the interval is narrow: the two versions really are about the same, which is useful to know when B is cheaper.
