# E04. Shrink the gap

**Scenario.** Membership inference rides on members having higher confidence than non-members (lesson 4). One defence pulls overconfident scores down to a ceiling, so a member at 0.99 and a non-member at 0.80 both read as 0.80 and the gap the attacker relied on shrinks.

**Task.** Using NumPy, write `cap_confidence(confidences, ceiling)`.

- Return a NumPy array where every value above `ceiling` is replaced by `ceiling`, and values at or below `ceiling` are unchanged.

**Hints.** `np.minimum(confidences, ceiling)` caps each value at the ceiling.

**What if** you used `np.maximum`? You would raise low scores up to the ceiling instead of pulling high ones down, widening the gap rather than shrinking it. Capping is `minimum`.

**This is a piece of the project.** Capping returned confidence is one of the privacy controls you apply and re-measure.
