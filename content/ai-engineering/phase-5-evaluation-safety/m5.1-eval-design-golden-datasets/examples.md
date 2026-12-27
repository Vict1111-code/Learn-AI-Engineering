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
