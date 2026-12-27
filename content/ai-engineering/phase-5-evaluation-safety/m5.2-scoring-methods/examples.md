# Worked examples: Scoring methods

## Example 1. Picking the scorer for each check

| Check | Scorer | Why |
|---|---|---|
| The reply is valid JSON with `order_id` | Code | Parse it; a failure is unambiguous |
| The refund window is 7 to 10 working days | Code, with a judge for answers in words | Figures are easy; paraphrases need understanding |
| No phone number outside our list | Code | A regular expression and an allow-list |
| The tone suits a worried customer | Model judge, validated against people | Code cannot see tone |
| The new prompt is clearer than the old one | Pairwise judge, both orders | Comparing is easier than grading |

**Scenario.** *The team wants one "quality" judge for all five.* Then a failure tells nobody what broke. Five small scorers each say exactly what failed.

## Example 2. Why accuracy hides a bad judge

```python
human = [1] * 90 + [0] * 10
always_pass = [1] * 100

accuracy = sum(h == j for h, j in zip(human, always_pass)) / len(human)
tnr = sum(h == 0 and j == 0 for h, j in zip(human, always_pass)) / human.count(0)
print(f"accuracy {accuracy:.0%}, TNR {tnr:.0%}")
```

It prints:

```text
accuracy 90%, TNR 0%
```

**Scenario.** *A vendor quotes "92% agreement with humans" for their judge.* Ask for TPR and TNR on your data, and how many failures the labelled set contained.

## Example 3. Correcting a raw pass rate

| Judge on test | Raw production pass rate | Corrected |
|---|---|---|
| TPR 0.95, TNR 0.95 | 80% | (0.80 + 0.95 − 1) / (0.95 + 0.95 − 1) = 83.3% |
| TPR 0.95, TNR 0.70 | 80% | (0.80 + 0.70 − 1) / (0.95 + 0.70 − 1) = 76.9% |
| TPR 0.60, TNR 0.45 | 80% | not possible: TPR + TNR is below 1, the judge is worse than chance |

**Scenario.** *A lenient judge (low TNR) reports 80%.* The true rate is lower, because the judge passes some failures. A strict judge errs the other way.

## Example 4. Reading a pairwise result

| Pairs | Consistent in both orders | Win rate of the new prompt | 95% interval |
|---|---|---|---|
| 50 | 62% | 60% | about 46% to 72% |
| 200 | 64% | 58% | about 51% to 65% |
| 800 | 63% | 58% | about 55% to 61% |

**Scenario.** *Two weeks after the 50-pair test, the team still argues about the winner.* At 50 pairs the interval includes 50%; at 800 it clearly does not. Decide how many pairs you need before you run, not after.
