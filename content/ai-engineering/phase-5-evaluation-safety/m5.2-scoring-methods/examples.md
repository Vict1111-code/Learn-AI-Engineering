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

## Example 5. Exact, normalised or word overlap?

Four answers to "What is the delivery fee for orders under N50,000?", scored three ways against the reference (lesson 1 and exercise 1): plain equality, equality after normalising, and token F1.

```python
import re
import string


def norm(text):
    text = text.lower().replace(",", "")
    text = "".join(ch for ch in text if ch not in string.punctuation or ch == ".")
    text = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", text)
    return " ".join(w for w in text.split() if w not in {"a", "an", "the"})


def f1(output, reference):
    o, r = norm(output).split(), norm(reference).split()
    common = sum(min(o.count(w), r.count(w)) for w in set(o))
    if common == 0:
        return 0.0
    p, rec = common / len(o), common / len(r)
    return 2 * p * rec / (p + rec)


reference = "The delivery fee is N3,500."
for answer in ["The delivery fee is N3,500.", "delivery fee is n3500",
               "It costs N3,500 to deliver.", "The delivery fee is N5,300."]:
    print(f"{answer!r:32} exact={answer == reference!s:5} "
          f"normalised={norm(answer) == norm(reference)!s:5} F1={f1(answer, reference):.2f}")
```

It prints:

```text
'The delivery fee is N3,500.'    exact=True  normalised=True  F1=1.00
'delivery fee is n3500'          exact=False normalised=True  F1=1.00
'It costs N3,500 to deliver.'    exact=False normalised=False F1=0.22
'The delivery fee is N5,300.'    exact=False normalised=False F1=0.75
```

Plain equality fails a correct answer for a missing full stop. Normalising fixes that. Token F1 gives a correct paraphrase only 0.22, and a wrong fee 0.75, because three of its four words match.

**Scenario.** *The team sets "F1 above 0.7 is a pass".* The wrong fee passes and the paraphrase fails. For a fee, the right check is to pull out the number and compare it; F1 is only a rough partial-credit signal.

*What if...?* the answer says "N3,500 (three thousand five hundred naira)"? Normalised match fails on the extra words. Extract the amount with a regular expression and compare numbers instead.

## Example 6. Checking a judge before you trust it

Before you pay for a model judge, you validate its design on answers an expert already labelled (lesson 4). Here the "judge" is a plain function standing in for the prompt, so you can run it in the page.

```python
def fake_judge(answer):
    """A judge prompt we are validating, played here by a plain function."""
    text = answer.lower()
    return 1 if "7" in text and "working days" in text else 0


labelled = [   # (answer, expert verdict: 1 = states the refund policy correctly)
    ("Refunds reach you within 7 working days.", 1),
    ("You get your money back in 7 working days after we collect the item.", 1),
    ("Seven working days, once the item is back with us.", 1),
    ("Refunds take 7 to 10 working days, unless you paid on delivery.", 1),
    ("Refunds take 17 working days.", 0),
    ("It is 7 days, weekends included.", 0),
    ("Refunds are instant.", 0),
    ("Not 7 working days any more; the policy changed.", 0),
]
human = [y for _, y in labelled]
judge = [fake_judge(a) for a, _ in labelled]
tpr = sum(j for j, h in zip(judge, human) if h == 1) / human.count(1)
tnr = sum(1 - j for j, h in zip(judge, human) if h == 0) / human.count(0)
print(f"TPR {tpr:.2f}  TNR {tnr:.2f}")
for (answer, h), j in zip(labelled, judge):
    if h != j:
        print(f"expert {h}, judge {j}: {answer}")
```

It prints:

```text
TPR 0.75  TNR 0.50
expert 1, judge 0: Seven working days, once the item is back with us.
expert 0, judge 1: Refunds take 17 working days.
expert 0, judge 1: Not 7 working days any more; the policy changed.
```

The judge misses a correct answer written in words ("Seven") and passes two wrong ones, because "17" contains "7" and it cannot read "not". A TNR of 0.50 means it passes half the failures.

**Scenario.** *The judge's pass rate on production is 85 percent.* With a TNR this low, many of those passes are failures it did not catch; correct the rate (example 3) or, better, fix the judge and measure again.

*What if...?* you had only looked at the overall agreement, 5 out of 8? It hides that every mistake on the fail side lets a wrong policy answer through, which is the costly kind.

## Example 7. A judge that likes whatever it reads first

A simulated pairwise judge that picks the first answer 80 percent of the time unless the second is clearly better. Each pair is judged in both orders (lesson 5 and exercise 3 of this module).

```python
import random

rng = random.Random(4)


def lazy_judge(first, second):
    """Prefers whatever it reads first, unless the other answer is much better."""
    if second["quality"] - first["quality"] >= 2:
        return "second"
    return "first" if rng.random() < 0.8 else "second"


pairs = [({"quality": rng.randint(1, 5)}, {"quality": rng.randint(1, 5)}) for _ in range(200)]
same, a_first_wins, b_first_wins = 0, 0, 0
for a, b in pairs:
    ab = "A" if lazy_judge(a, b) == "first" else "B"
    ba = "B" if lazy_judge(b, a) == "first" else "A"
    same += ab == ba
    a_first_wins += ab == "A"
    b_first_wins += ba == "B"
print(f"A wins when shown first: {a_first_wins / len(pairs):.0%}")
print(f"B wins when shown first: {b_first_wins / len(pairs):.0%}")
print(f"same winner in both orders: {same / len(pairs):.0%}")
```

It prints:

```text
A wins when shown first: 63%
B wins when shown first: 56%
same winner in both orders: 54%
```

Each system wins most often when it is shown first, and only about half the pairs get the same winner in both orders. On a single order, the "winner" would mostly be whichever system the script happened to show first.

**Scenario.** *A vendor's leaderboard judged each pair once, always with the new model first.* Its win rate says as much about position as about quality. Ask for both orders and the share of consistent verdicts.

*What if...?* you count an inconsistent pair as a tie? That is the usual fix: position alone then cannot create a win, and the consistency rate tells you how much of the judge's output was noise.
