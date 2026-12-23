# E03. Tell attention where things are
**Scenario.** "Ada pays Musa" and "Musa pays Ada" contain the same words. For attention without positions they are the same text. A payment assistant that cannot tell them apart is useless. You write the two methods that repair this: the classic one with waves, and the rotary one that most of today's open models use.

**Task.**

- `sinusoidal(n, d, base=10000)`: an array `(n, d)`. For position `p` and pair number `i` (from 0 to `d/2 - 1`): column `2i` is `sin(p / base**(2i/d))`, and column `2i + 1` is the cosine of the same angle.
- `rotary(x, positions, base=10000)`: `x` has the shape `(..., tokens, d)`, and `positions` holds one number per token. The columns `2i` and `2i + 1` are the two coordinates of a point. Turn this point by the angle `position / base**(2i/d)`:
  - new `2i` = `a * cos - b * sin`
  - new `2i + 1` = `a * sin + b * cos`, where `a` and `b` are the old values.
  - Do not change `x` itself.
- `rotary_scores(q, k, start=0)`: the scores `q @ k` transposed, divided by the square root of `d`, after both have been turned. The first token has the position `start`.

All three raise `ValueError` if `d` is odd.

**What if** all positions grow by 100? With rotary positions, the scores stay exactly the same, because only the *distance* between two tokens counts. One test checks this. Think about why it matters for a text in the middle of a long document.
