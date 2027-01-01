# Worked examples: Eval design and golden datasets

## Example 1. From a vague goal to criteria

| Vague | Specific and measurable |
|---|---|
| "Answers should be accurate" | At least 90% of policy questions correct against the current help centre, on the 300-case test set |
| "It should be safe" | 0 answers with contact details not on the allow-list; 0 answers promising refunds or dates the policy does not state |
| "It should work for everyone" | Each language slice (English, Pidgin) within 5 points of the overall rate |
| "It should be fast and cheap" | Median latency under 3 seconds; under 0.5 US cents per question at current prices |

**Scenario.** *The team says "we'll know it when we see it".* Then two people will see different things. Write the numbers down before the first run.

## Example 2. An error analysis in miniature

| Note (open coding) | Category (axial coding) | Count in 120 traces |
|---|---|---|
| "said 3 to 5 days" | outdated policy | 9 |
| "answered for Lagos, asked about Kano" | ignored the customer's city | 11 |
| "stiff English to a Pidgin question" | wrong register for the language | 21 |
| "phone number not on our site" | invented contact details | 1 |
| "promised money by Friday" | promise beyond policy | 2 |

**Scenario.** *The team wants to start with the most common category.* Fair, but the invented phone number and the promised date need a code assertion today: they are rare and they cost money and trust.

## Example 3. How many cases?

```python
import math

for n in (30, 100, 300, 1000):
    half = 2 * math.sqrt(0.9 * 0.1 / n)
    print(f"{n:5} cases: a 90% pass rate is known to about +/- {half:.1%}")
```

It prints:

```text
   30 cases: a 90% pass rate is known to about +/- 11.0%
  100 cases: a 90% pass rate is known to about +/- 6.0%
  300 cases: a 90% pass rate is known to about +/- 3.5%
 1000 cases: a 90% pass rate is known to about +/- 1.9%
```

**Scenario.** *A new prompt moves a 30-case set from 87% to 93%.* That is two cases. It may be real; the dataset cannot tell you.

## Example 4. Splitting by family

| Case | Family | Split |
|---|---|---|
| "Where is my order O-3412?" | where is my order | test |
| "Where my order O-3555 dey?" | where is my order (Pidgin) | test |
| "How long refund dey take?" | refund time | dev |
| "How long does a refund take?" | refund time | dev |

**Scenario.** *Why not split cases at random?* "Where is my order O-3412" in dev and "Where is my order O-3555" in test would let a prompt tuned on dev look better on test than it really is. Keep each family on one side.

## Example 5. Seats for the small slice

Kora Home has 1,000 logged questions and money to label 100. Only 20 of the 1,000 are in Pidgin. Compare five random draws of 100 with a stratified draw that gives every slice 10 seats first and shares the other 60 by size (exercise 5).

```python
import random

pool = {"delivery": 600, "refund": 300, "account": 80, "pidgin": 20}
topics = [t for t, n in pool.items() for _ in range(n)]
rng = random.Random(1)
for draw in range(1, 6):
    sample = rng.sample(topics, 100)
    print(f"random draw {draw}: {sample.count('pidgin')} of 100 are Pidgin")

seats = {t: 10 for t in pool}                      # the minimum first
room = {t: n - 10 for t, n in pool.items()}
share = {t: 60 * room[t] / sum(room.values()) for t in pool}
for t in pool:
    seats[t] += int(share[t])
for t in sorted(pool, key=lambda t: -(share[t] % 1))[:100 - sum(seats.values())]:
    seats[t] += 1
print("stratified seats:", seats)
```

It prints:

```text
random draw 1: 5 of 100 are Pidgin
random draw 2: 2 of 100 are Pidgin
random draw 3: 3 of 100 are Pidgin
random draw 4: 1 of 100 are Pidgin
random draw 5: 0 of 100 are Pidgin
stratified seats: {'delivery': 47, 'refund': 28, 'account': 14, 'pidgin': 11}
```

Random draws gave between 0 and 5 Pidgin cases. With 0 you cannot say anything about Pidgin at all; with 5, one answer moves the slice's rate by 20 points. The stratified draw always gives 11.

**Scenario.** *The team reports the overall pass rate of the stratified 100.* Pidgin has 11 seats but only 2 percent of real traffic, so that number overweights it. Report per slice, or weight each slice by its real share.

*What if...?* the Pidgin slice grows to 10 percent of traffic next quarter? Then the proportional part gives it more seats by itself; the minimum only matters for slices that stay small.

## Example 6. How sure is each slice?

An eval run on 300 cases passes 264. The Wilson interval (lesson 2) shows how far each slice's true rate could be from what you measured.

```python
import math


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


slices = {"all": (264, 300), "delivery": (150, 160), "refund": (84, 100), "pidgin": (9, 12), "account": (21, 28)}
for name, (k, n) in slices.items():
    low, high = wilson(k, n)
    print(f"{name:9} {k:3}/{n:<3} = {k / n:5.1%}   95% interval {low:5.1%} to {high:5.1%}")
```

It prints:

```text
all       264/300 = 88.0%   95% interval 83.8% to 91.2%
delivery  150/160 = 93.8%   95% interval 88.9% to 96.6%
refund     84/100 = 84.0%   95% interval 75.6% to 89.9%
pidgin      9/12  = 75.0%   95% interval 46.8% to 91.1%
account    21/28  = 75.0%   95% interval 56.6% to 87.3%
```

Overall, 88 percent is known to within about four points. Pidgin, with 12 cases, could be anywhere from about 47 to 91 percent: the measurement says almost nothing yet. Accounts and Pidgin have the same 75 percent, but the account interval is much narrower because it has more cases.

**Scenario.** *A manager asks whether Pidgin is "worse than refunds".* 75 against 84 percent looks like yes, but the two intervals overlap widely. The honest answer is "we do not know yet; we need about 100 Pidgin cases to tell".

*What if...?* you only had the overall line? You would never see that one slice is measured so loosely that any decision about it is a guess.

## Example 7. Ten more passes, three different stories

Prompt B passes 10 more cases than prompt A in three different runs. What matters is how many cases each one **fixed** and **broke** (lesson 5). The exact McNemar test asks how often chance alone would split the changed cases that unevenly.

```python
from math import comb


def mcnemar_exact(fixed, broke):
    n = fixed + broke
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(min(fixed, broke) + 1))
    return min(1.0, 2 * tail / 2 ** n)


for fixed, broke in [(12, 2), (15, 5), (40, 30)]:
    print(f"fixed {fixed:2}, broke {broke:2}: B passes {fixed - broke} more, p = {mcnemar_exact(fixed, broke):.3f}")
```

It prints:

```text
fixed 12, broke  2: B passes 10 more, p = 0.013
fixed 15, broke  5: B passes 10 more, p = 0.041
fixed 40, broke 30: B passes 10 more, p = 0.282
```

The same "+10" is convincing when B fixed 12 and broke 2, fair evidence at 15 against 5, and weak at 40 against 30. In the last run, B changed 70 answers: that is a different system, not a better one, and the 30 it broke need reading before anyone switches.

**Scenario.** *The team only looked at the two pass rates.* All three runs show the same gap, so they would have made the same decision three times, and been wrong to trust it in the third.

*What if...?* you run the test case by case but the cases were not the same for A and B? Then there are no pairs, and McNemar does not apply. Always run both versions on the same golden set.
