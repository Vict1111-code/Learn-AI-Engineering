---
id: c05
title: Pairwise judging, position bias and ratings
minutes: 45
---

## In plain words

At a tasting, people find it easy to say which of two jollof rice pots they prefer, and hard to give one pot a mark out of ten. Comparing two answers side by side works the same way for people and for model judges. But a judge, like a tired taster, may favour whichever pot it tries first, or the bigger portion. So you show each pair in both orders and count draws honestly. Remember this: compare in both orders, or the order may be what you are measuring.

## Concept

Sometimes "does this pass?" is the wrong question. For "which answer is clearer?" or "which summary would a customer prefer?", people find it far easier to **compare two outputs** than to grade one on an absolute scale, and so do model judges. This is **pairwise** evaluation: show the judge (or a person) answer A and answer B for the same input, and ask which is better, or whether they are tied.

Pairwise results become a **win rate** ("the new prompt wins 61 percent of comparisons against the old one") or, with many systems, a **rating** like Elo, which is how public leaderboards such as LMArena (formerly Chatbot Arena) rank models from millions of human votes.

## Deep dive

**Position bias is the first thing to handle.** Many judges prefer whichever answer comes first (some prefer the second). Zheng and others found strong models changing their verdict on a sizeable share of pairs just because the order was swapped. The fix is standard: **judge every pair twice, in both orders**. If the two verdicts agree, keep it. If they disagree, count it as a tie, because the judge could not tell them apart beyond the order. Report the **consistency rate** (the share of pairs with the same verdict in both orders); a low rate means the judge is mostly noise for this task.

**Ties are information.** Let the judge say "tie". Forcing a winner between two equally good answers adds noise. When you compute a win rate, the common convention counts a tie as half a win for each side.

**Win rate with an interval.** A win rate over n pairs is a proportion, so the Wilson interval from Module 5.1 applies. With 100 pairs and a 58 percent win rate, the interval runs from roughly 48 to 67 percent: not yet evidence that the new system is better. Pairwise comparisons are paired by construction (same input), which is why they detect differences with fewer cases than comparing two separate pass rates.

**From many pairs to a ranking.** With several systems, comparing every pair on every input is expensive. Rating systems turn a stream of pairwise results into one score per system:

- **Elo** updates two ratings after each match. The expected score of A against B is 1 / (1 + 10^((R_B − R_A) / 400)); after the match, R_A moves by K × (actual − expected). It depends on the order of matches.
- **Bradley–Terry** fits all results at once: each system gets a strength, and the chance that A beats B is strength_A / (strength_A + strength_B). It does not depend on order, which is why LMArena moved to it.

**Pairwise judges inherit the other biases.** A pairwise judge often picks the longer answer (verbosity bias) and the one written in its own style (self-preference). Check with a length-controlled test: compare pairs where people judged the shorter answer better, and see how often the judge agrees. LMArena publishes a "style control" ranking for exactly this reason.

**When not to use pairwise.** For objective criteria with a right answer (is the refund window correct?), pointwise with a reference is cheaper and more interpretable: a pairwise win tells you B is better than A, not that B is good. Use pairwise for preference and quality, pointwise for correctness and safety.

## Technical example

Judging each pair in both orders, turning inconsistent pairs into ties, and computing the win rate:

```python
pairs = [
    ("B", "B"), ("B", "A"), ("A", "A"), ("B", "B"), ("B", "B"),
    ("A", "B"), ("B", "B"), ("tie", "tie"), ("B", "A"), ("B", "B"),
]

final = []
for first_order, swapped in pairs:
    final.append(first_order if first_order == swapped else "tie")

consistent = sum(a == b for a, b in pairs) / len(pairs)
wins_b = final.count("B") + 0.5 * final.count("tie")
print("final verdicts:", final)
print(f"consistency {consistent:.0%}, B win rate {wins_b / len(final):.0%}")
```

It prints:

```text
final verdicts: ['B', 'tie', 'A', 'B', 'B', 'tie', 'B', 'tie', 'tie', 'B']
consistency 70%, B win rate 70%
```

Here the verdict was already translated back to the system names after swapping the order. Without the swap, the first order alone gives B 7 wins and a tie out of 10 (75 percent); with it, 70 percent, because two of B's wins and one of A's depended on position.

Elo ratings from a list of matches between three prompts:

```python
def elo(matches, k=32, start=1000):
    rating = {}
    for a, b, score_a in matches:
        ra, rb = rating.setdefault(a, start), rating.setdefault(b, start)
        expected_a = 1 / (1 + 10 ** ((rb - ra) / 400))
        rating[a] = ra + k * (score_a - expected_a)
        rating[b] = rb + k * ((1 - score_a) - (1 - expected_a))
    return rating

matches = [("v1", "v2", 0), ("v2", "v3", 1), ("v1", "v3", 0.5), ("v2", "v1", 1),
           ("v3", "v1", 0), ("v2", "v3", 1), ("v1", "v2", 0), ("v3", "v2", 0.5)]
for name, r in sorted(elo(matches).items(), key=lambda kv: -kv[1]):
    print(name, round(r))
```

It prints:

```text
v2 1065
v1 974
v3 961
```

## Real-life scenario

A team compared their new support prompt against the old one with a pairwise judge and saw the new prompt win 71 percent of 200 comparisons. They had shown the new answer first every time. Rerun in both orders, the consistency rate was 64 percent, and after counting the inconsistent pairs as ties the win rate fell to 56 percent, with a Wilson interval from about 49 to 63 percent: no clear winner. They kept both prompts in a small live A/B test instead of declaring victory.

**What if** they had needed an answer that day? The honest one was "not detectably better on this set", which is a perfectly good result. A pairwise eval that ignores position can make any change look like an improvement.

## Common mistakes

- Judging each pair in only one order.
- Forcing a winner instead of allowing ties.
- Reporting a win rate on 50 pairs with no interval.
- Using pairwise for correctness, where a pointwise check with a reference is clearer.
- Comparing Elo ratings from different sets of matches or prompts as if they were on one scale.

## Check yourself

1. Why does judging each pair in both orders reduce position bias?
2. A judge has a consistency rate of 55 percent. What does that tell you?
3. How do you count ties in a win rate?
4. Why does Bradley–Terry not depend on the order of matches while Elo does?
