# Worked examples: Data labeling and quality

All data below is synthetic and generated with fixed seeds. The numbers in Examples 1 to 6 come from the lesson snippets. Examples 7 to 12 are small enough to run here: press Run and you get the same digits.

## Example 1. Two pairs, 92% each

Pair one labels balanced classes: agreement 0.922, kappa 0.845. Pair two labels a class that appears 5% of the time: agreement 0.916, kappa 0.294. When the first person in pair two says "urgent", the second agrees 38% of the time.

**Scenario.** A supplier's contract promises "at least 90% agreement between labellers". *What if you accept that clause for a rare class?* Pair two passes, and you pay for labels that are close to useless. Ask for kappa, and for agreement on the rare class.

## Example 2. Rare is not the same as hard

With clear rules, the same 5% class reaches agreement 0.988 and kappa 0.883.

**Scenario.** A manager says "urgent messages are just too rare to label well". *What does this example say?* The rules are the problem, not the rarity. An hour spent on the guideline beats ten thousand more labels.

## Example 3. The same afternoon, spent two ways

15.2% of labels are wrong. Reviewing 400 random rows moves test accuracy from 0.762 to 0.791. Reviewing the 400 most suspicious rows moves it to 0.817. All labels clean would give 0.846.

**Scenario.** You have one expert for one afternoon. *What do you put in front of her?* The flagged rows: 78.2% of them are wrong, so most of her time goes into real corrections instead of confirming good labels.

## Example 4. The suspicious row that was right

About one flagged row in five in Example 3 had a correct label.

**Scenario.** A teammate writes a script that deletes everything flagged. *What if it runs every night?* The dataset slowly loses its unusual but correct cases. The model improves on easy tickets, gets worse on the hard ones, and the average score hides it.

## Example 5. No duplicates, yet full of copies

1,511 rows, 0 exact duplicates. Random split: accuracy 0.95. Copies of a record kept on one side: 0.633.

**Scenario.** A crop disease model scores 95% in the lab and fails on the first farm. *What if there were ten photos of each plant?* It had learned to recognise plants, not diseases. Split by plant and the lab score would have warned you.

## Example 6. A valid file that was wrong

Prices arrive in kobo instead of naira. Every cell is a positive number and nothing is missing. The median is 100 times last week's.

**Scenario.** The nightly job is green and the shop's prices are absurd. *Which check was missing?* A comparison of medians between batches, set to stop when the value moves by more than a factor of two.

## Example 7. 96% agreement, kappa 0.31

Example 1 in miniature. 100 customer messages, of which the first labeller marks 3 as urgent and the second marks 3, but mostly different ones. Kappa removes the agreement that luck alone would give when almost everything is "normal".

```python
from collections import Counter

def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] / n * cb[k] / n for k in set(a) | set(b))
    return po, (po - pe) / (1 - pe)

# 100 messages, 5 really urgent. Both labellers mark almost everything "normal".
a = ["urgent"] * 3 + ["normal"] * 97
b = ["urgent"] * 1 + ["normal"] * 4 + ["urgent"] * 2 + ["normal"] * 93
po, k = kappa(a, b)
print(f"agreement {po:.2f}, kappa {k:.2f}")
both = sum(x == y == "urgent" for x, y in zip(a, b))
print(f"the first says urgent {a.count('urgent')} times; the second agrees on {both} of them")
```

It prints:

```text
agreement 0.96, kappa 0.31
the first says urgent 3 times; the second agrees on 1 of them
```

The two agree on 96 messages out of 100, which sounds excellent. But two people who each picked 3 messages at random and called them urgent would already agree on about 94 (0.97 × 0.97 + 0.03 × 0.03 = 0.94). Kappa is 0.31, and on the only class that matters they agree once. Exercise E01 computes this measure; report it, and the agreement on the rare class, instead of the 96%.

**Scenario.** A labelling supplier sends a weekly report: "agreement 96%". *What if you ask for kappa and for agreement on urgent messages?* You find that the urgent labels, the ones your model is for, are close to a coin flip, and you fix the guideline before buying more labels.

## Example 8. Two nurses, the same agreement, very different risk

Ratings from 0 (routine) to 3 (emergency). In both cases the second nurse disagrees on 2 of the 10 messages. In the first case each miss is one step; in the second, an emergency is called routine and a routine message an emergency.

```python
import numpy as np

def weighted_kappa(a, b, k):
    O = np.zeros((k, k))
    for x, y in zip(a, b):
        O[x, y] += 1
    i, j = np.indices((k, k))
    W = ((i - j) / (k - 1)) ** 2
    E = np.outer(O.sum(axis=1), O.sum(axis=0)) / O.sum()
    return 1 - (W * O).sum() / (W * E).sum()

nurse_a = [0, 1, 2, 3, 0, 1, 2, 3, 1, 2]
one_step = [1, 1, 2, 3, 0, 2, 2, 3, 1, 2]     # two misses, each by one step
far_away = [3, 1, 2, 3, 0, 1, 2, 0, 1, 2]     # two misses, emergency against routine
for name, b in (("one step off", one_step), ("far off", far_away)):
    same = sum(x == y for x, y in zip(nurse_a, b)) / len(b)
    print(f"{name:<13} agreement {same:.0%}  weighted kappa {weighted_kappa(nurse_a, b, 4):.2f}")
```

It prints:

```text
one step off  agreement 80%  weighted kappa 0.89
far off       agreement 80%  weighted kappa 0.14
```

Both pairs agree on 80% of the messages. Quadratic weighted kappa gives 0.89 to the near misses and 0.14 to the far ones, because a miss by three steps costs nine times a miss by one. Exercise E07 builds this measure.

**Scenario.** A hospital compares two triage teams by agreement alone. *What if one team's few misses are all emergencies rated routine?* Agreement says the teams are equal. Weighted kappa, and the confusion table behind it, show which team needs training first.

## Example 9. No exact duplicates, three copies of one ticket

Four support tickets. Three are the same complaint, written three ways. An exact check finds nothing; a similarity on pieces of three characters (shingles) finds them.

```python
def shingles(text, k=3):
    t = " ".join(text.lower().split())
    return {t[i:i + k] for i in range(len(t) - k + 1)}

def jaccard(a, b):
    return len(a & b) / len(a | b)

tickets = ["My token did not load after payment",
           "MY TOKEN DID NOT LOAD AFTER PAYMENT!!",
           "my token did not load after my payment",
           "I cannot see my meter balance"]
print("exact duplicates:", len(tickets) - len(set(tickets)))
s = [shingles(t) for t in tickets]
for j in range(1, 4):
    print(f"ticket 0 and ticket {j}: similarity {jaccard(s[0], s[j]):.2f}")
```

It prints:

```text
exact duplicates: 0
ticket 0 and ticket 1: similarity 0.94
ticket 0 and ticket 2: similarity 0.89
ticket 0 and ticket 3: similarity 0.09
```

The exact check reports 0 duplicates. The shingle similarity between ticket 0 and the shouted copy is 0.94, and 0.89 with the copy that has one extra word, while the unrelated ticket scores 0.09. Exercise E05 turns these pairs into groups, and E06 keeps each group on one side of the split.

**Scenario.** A classifier for support tickets scores 95% on a random split. *What if the same customer wrote the same ticket three times?* One copy in training and one in testing make the test an open-book exam. Group the near copies first, then split.

## Example 10. Five customers, seven rows

A table of customers is joined with a table of their plans. The plans table has two customers with two rows each, and one customer with none.

```python
from collections import Counter

customers = [{"id": f"C{i}"} for i in range(1, 6)]
plans = [{"id": "C1", "plan": "daily"}, {"id": "C2", "plan": "weekly"}, {"id": "C2", "plan": "daily"},
         {"id": "C3", "plan": "monthly"}, {"id": "C5", "plan": "weekly"}, {"id": "C5", "plan": "weekly"}]

count = Counter(p["id"] for p in plans)
rows_after = sum(max(count[c["id"]], 1) for c in customers)
print("customers:", len(customers), " rows after the left join:", rows_after)
print("keys repeated in plans:", sorted(k for k, n in count.items() if n > 1))
print("customers with no plan:", [c["id"] for c in customers if count[c["id"]] == 0])
```

It prints:

```text
customers: 5  rows after the left join: 7
keys repeated in plans: ['C2', 'C5']
customers with no plan: ['C4']
```

The left join turns 5 customers into 7 rows, because C2 and C5 appear twice in the plans table (C5 even has the same plan twice, a copy). C4 has no plan at all and would get empty columns. Exercise E08 audits a join before anyone trusts it, and a safe join refuses repeated keys.

**Scenario.** A churn model counts how many customers left last month. *What if the customer table was joined with plans first?* Every customer with two plans is counted twice, the churn rate is wrong, and the labels of the training set are wrong with it.

## Example 11. Every cell is valid, the file is wrong

Example 6, runnable. Tonight's prices arrive in kobo instead of naira. The cell checks ask "is it a positive number?", and the batch check compares tonight's median with last week's.

```python
import statistics

last_week = [1500, 2200, 800, 3500, 1200, 950, 4100]          # prices in naira
tonight = [150000, 220000, 80000, 350000, 120000, 95000]     # the same shop, now in kobo

def checks(rows):
    problems = [f"row {i}: not a positive number" for i, x in enumerate(rows) if not (isinstance(x, (int, float)) and x > 0)]
    ratio = statistics.median(rows) / statistics.median(last_week)
    if ratio > 2 or ratio < 0.5:
        problems.append(f"median moved by a factor of {ratio:.1f}")
    return problems or ["ok"]

print("type and range checks:", [p for p in checks(tonight) if p.startswith("row")] or "none failed")
print("all checks:", checks(tonight))
```

It prints:

```text
type and range checks: none failed
all checks: ['median moved by a factor of 90.0']
```

No cell fails: every price is a positive number. Only the batch check notices that the median moved by a factor of 90, far outside the allowed factor of 2. Exercise E04 of this module writes both kinds of check.

**Scenario.** The nightly retraining job is green and the shop's prices are absurd the next morning. *What if the pipeline had stopped on the median check?* One failed job and one message to the supplier, instead of a week of wrong prices and a model trained on them.

## Example 12. Which labels should the expert read first?

Eight tickets with out-of-fold probabilities for two classes. Each class gets a threshold: how confident the model usually is about the rows that carry that label. A row is suspicious when the model is at least that confident about another class.

```python
import numpy as np

labels = np.array([0, 0, 0, 1, 1, 1, 0, 1])                    # 0 = billing, 1 = fault
probs = np.array([[0.9, 0.1], [0.8, 0.2], [0.15, 0.85], [0.2, 0.8],
                  [0.3, 0.7], [0.9, 0.1], [0.6, 0.4], [0.45, 0.55]])   # out-of-fold
threshold = np.array([probs[labels == j, j].mean() for j in range(2)])
print("usual confidence per class:", threshold.round(3).tolist())
issues = []
for i, (label, p) in enumerate(zip(labels, probs)):
    sure = [j for j in range(2) if p[j] >= threshold[j]]
    if sure and max(sure, key=lambda j: p[j]) != label:
        issues.append(i)
print("look at these rows first:", sorted(issues, key=lambda i: probs[i, labels[i]]))
```

It prints:

```text
usual confidence per class: [0.612, 0.538]
look at these rows first: [5, 2]
```

Rows 5 and 2 are flagged. Row 5 is labelled "fault" but the model gives "billing" 0.9; row 2 is labelled "billing" and gets 0.85 for "fault". Row 6 is uncertain (0.6 against 0.4) but not above the thresholds, so it is not flagged: unsure is not the same as wrong. Exercise E03 is this method at full size.

**Scenario.** The expert has one hour. *What if you hand over random tickets?* Most of the hour goes into confirming labels that were right. Give the flagged rows first, most suspicious first, and let the expert decide; nothing is deleted.
