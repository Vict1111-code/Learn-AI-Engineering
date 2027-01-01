# E08. Verbosity bias: does the judge just like long answers?

**Scenario.** Since the team switched to a pairwise judge, every prompt change that made answers longer has "won". A support lead in Abuja suspects the judge, not the answers. You have a sample of pairs that a person also judged. For each pair you know the length of both answers, the judge's verdict and the person's verdict. You measure how often each of them picks the longer answer, list the pairs where the judge went for the longer answer against the person, and try a simple correction.

Only the Python standard library is needed.

**Task.** In `solution.py`. A pair is a dict `{"id", "len_a", "len_b", "judge", "human"}`, where the verdicts are `"A"`, `"B"` or `"tie"` and the lengths are in words.

- `longer_wins(pairs, who="judge")`: among the pairs where the lengths differ and `pair[who]` is not `"tie"`, the share where `who` picked the longer answer, rounded to 4 places. `0.0` if there are no such pairs. Raise `ValueError` unless `who` is `"judge"` or `"human"`.
- `bias_gap(pairs)`: `longer_wins(pairs, "judge") - longer_wins(pairs, "human")`, rounded to 4 places.
- `flips_to_longer(pairs)`: the ids, in order, of pairs with different lengths where the judge picked the longer answer and the person did not (the person picked the shorter one or a tie).
- `length_penalty_verdict(pair, max_ratio=1.5)`: if the judge picked the longer answer and it is more than `max_ratio` times as long as the other, return `"tie"`; otherwise return the judge's verdict unchanged (also when the lengths are equal or the judge said tie).

**Why this is a piece of the project.** Lesson 5 names verbosity bias. This is how you measure it on your own data before you trust a pairwise judge's win rates, and what you cite in the report if you add a length rule to the judge's instructions.

**What if** people also prefer longer answers? Then the gap is small and the judge is simply agreeing with them. The bias is the *difference*, which is why you need the human column.

**What if** the penalty makes things worse? A length rule turns some correct wins into ties. Check the corrected verdicts against the people again, exactly as you validated the judge in lesson 4, and keep the rule only if agreement goes up.
