---
id: c01
title: "Labels: deciding what the right answer is"
minutes: 60
---

## In plain words

Ask three market inspectors to mark stalls as clean or dirty, and they will disagree unless they share a clear rule book. A model learns from whatever the inspectors wrote down, confusion included. So you write the rules, try them on a small pile first, and measure how often people agree beyond what luck would give. When almost every stall is clean, two lazy inspectors who mark everything clean still agree most of the time. Remember: clear rules, and agreement measured beyond chance, come before any model.

## Concept

A supervised model learns whatever the labels say. If the labels are vague or inconsistent, the model learns to be vague and inconsistent, and no algorithm can repair that. **Labeling** is the work of attaching the right answer to each example. It is not a chore to hand off and forget: it is where you decide what the product actually means by "urgent", "spam" or "good answer". This lesson covers writing instructions people can follow, measuring whether they agree, and combining several opinions into one label. The same skills return later in the course, when you judge the answers of language models.

## Deep dive

**Write the guideline before the labels.** A useful guideline fits on two pages and has: the question in one sentence, a definition for each label, two clear examples and two *borderline* examples per label with the reason, and what to do when unsure. "Mark urgent if the customer is upset" is weak. "Mark urgent if waiting one working day could cost the customer money or access" can be applied by a stranger.

**Always allow "unsure".** Without it people guess, and guesses look exactly like knowledge in the file.

**Pilot, compare, repair.** Have two people label the same 50 to 100 items alone. Compare, discuss every disagreement, fix the guideline and repeat with new items. Two or three short rounds cost a day and save months.

**Measure agreement honestly.** Percent agreement flatters you when one label is common. **Cohen's kappa** removes the agreement you would expect by luck:

`kappa = (observed - expected) / (1 - expected)`

It is 1 for perfect agreement and about 0 for chance level. As a loose habit, above 0.8 is strong, 0.6 to 0.8 is workable, and below 0.6 means the guideline or the task needs work. These bands are conventions, not laws. You compute kappa in Exercise E01. For more than two labellers, look up Fleiss' kappa or Krippendorff's alpha.

**Agreement is a ceiling.** If two experts agree on 85% of cases, a model that scores 95% against one of them has mostly learned that person's habits.

**Several labels per item.** For hard or important items collect three or more opinions. A majority vote treats a careful expert and a random clicker alike. Hide a few **gold questions** with known answers in the work, measure each person's accuracy, and weight their votes. Send ties and close calls to an expert. You build this in Exercise E02.

**Look after the people.** Labellers make product decisions all day. Pay fairly, give them a way to question the rules, and be careful with disturbing material. A labeller who asks "what about this case?" has just improved your dataset.

**Language models as labellers.** A model can draft labels cheaply. Treat it as one more labeller: test it against gold questions, measure kappa with humans, and have people review the uncertain cases. Remember that it makes the *same* mistakes every time, so its errors do not average out.

## Technical example

```python
import numpy as np
from sklearn.metrics import cohen_kappa_score

rng = np.random.default_rng(1)
n = 2000

def second_opinion(first, flip_urgent, flip_normal):
    """A second labeller who disagrees with the first at different rates per class."""
    r = rng.random(len(first))
    return np.where(first == 1, np.where(r < flip_urgent, 0, 1), np.where(r < flip_normal, 1, 0))

balanced = (rng.random(n) < 0.50).astype(int)
rare = (rng.random(n) < 0.05).astype(int)
pairs = {
    "balanced classes, careful": (balanced, second_opinion(balanced, 0.08, 0.08)),
    "rare class, careful": (rare, second_opinion(rare, 0.10, 0.005)),
    "rare class, vague rules": (rare, second_opinion(rare, 0.60, 0.05)),
}
for name, (a, b) in pairs.items():
    both = np.mean(b[a == 1])
    print(f"{name:<27} agreement {np.mean(a == b):.3f}   kappa {cohen_kappa_score(a, b):.3f}   second agrees on class 1: {both:.2f}")
```

Running it prints:

```text
balanced classes, careful   agreement 0.922   kappa 0.845   second agrees on class 1: 0.92
rare class, careful         agreement 0.988   kappa 0.883   second agrees on class 1: 0.89
rare class, vague rules     agreement 0.916   kappa 0.294   second agrees on class 1: 0.38
```

Read the first and third rows together. Both pairs agree on about 92% of the items (0.922 and 0.916), so a report with only that number would call them equally good. Kappa tells them apart: 0.845 for the first and 0.294 for the third. In the third pair only 5% of items are "urgent", and when the first person says urgent the second agrees only 38% of the time. Almost all of the agreement comes from the easy "normal" items. The middle row shows that a rare class is not the problem in itself: with clear rules, the same 5% class reaches a kappa of 0.883.

## Real-life scenario

A bank asks two teams to label complaints as "fraud" or "not fraud". They agree 95% of the time, and training begins. What if someone computes kappa first? It is 0.31. One team counts a customer who *shared a PIN* as fraud, and the other does not. That is not a labeling mistake but a policy question nobody had answered. The bank decides, the guideline gains one sentence and three examples, and the next round reaches 0.82. Without that hour, the model would have learned half of each policy.

## Common mistakes

- Reporting percent agreement on unbalanced labels.
- Writing the guideline after the labeling has started.
- No "unsure" option, or no plan for what happens to unsure items.
- Letting labellers see each other's answers, which measures copying.
- Forcing a label on every tie.

## Check yourself

1. Two people agree on 96% of items, and 96% of items are "normal". What might kappa be, and why?
2. Why are borderline examples more useful in a guideline than obvious ones?
3. What if your best labeller has an accuracy of 0.55 on gold questions? What does that say about the task?
4. Two experts agree on 85% of cases. A colleague promises a model with 97% accuracy. What do you ask?
