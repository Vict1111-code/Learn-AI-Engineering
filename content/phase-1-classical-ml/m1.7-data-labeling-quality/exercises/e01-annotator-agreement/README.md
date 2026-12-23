# E01. Do your labellers really agree?
**Scenario.** Two people label 1,000 customer messages as "urgent" or "normal". They agree on 92% of them, and the manager is happy. But 90% of messages are normal, so two people who label almost everything "normal" without reading would also agree most of the time. You need a number that removes the luck.

**Task.** Implement, for two equally long lists of labels:

- `percent_agreement(a, b)`: the share of items with the same label. Raise `ValueError` if the lists are empty or differ in length.
- `cohen_kappa(a, b)`: `(po - pe) / (1 - pe)`. `po` is the observed agreement. `pe` is the agreement expected by chance: for each label, multiply the share of `a` that has it by the share of `b` that has it, then add these up. If `pe` is 1 (both used a single identical label for everything), return `1.0`.
- `disagreements(a, b)`: a dict `{(label_a, label_b): count}` for the pairs that differ, ordered from most to least frequent; ties in sorted order of the pair.

A kappa of 1 is perfect, 0 is what chance would give, and a negative value is worse than chance.

**What if** you only reported 92%? You would train a model on the "urgent" labels without knowing that the two people barely agree on what urgent means. The disagreement list shows which rule in the instructions is unclear.
