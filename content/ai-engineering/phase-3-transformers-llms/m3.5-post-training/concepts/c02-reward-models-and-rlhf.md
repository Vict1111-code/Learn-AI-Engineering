---
id: c02
title: "Reward models and RLHF"
minutes: 60
---

## In plain words

Imagine a cooking contest where the judges cannot say how good a soup is, but can always say which of two soups they prefer. After many such choices, you can train a helper who gives every soup a score that agrees with the judges most of the time. Then the cook practises against the helper instead of the busy judges. But the helper has habits of its own: if it learned that the judges like big bowls, the cook will soon serve huge bowls of average soup. Remember: a reward model is a copy of the judges, and the model will find every place where the copy is wrong.

## Concept

Examples show the model *one* good answer. But for most questions there are many good answers and many bad ones, and it is much easier for a person to say which of two answers is better than to write the perfect one. **Reinforcement learning from human feedback** (RLHF) uses exactly this. People compare answers. A **reward model** learns to predict their choice and gives every answer a score. Then the language model is trained to write answers with high scores, without moving too far from where it started.

## Deep dive

**The three steps of the classic recipe:**

1. **SFT:** fine-tune on examples written by people (lesson 1).
2. **Reward model:** the model writes several answers to a prompt, people rank them, and a second network learns to score them.
3. **Reinforcement learning:** the model writes answers, the reward model scores them, and an algorithm such as PPO changes the model in the direction of higher scores.

The best-known paper on this, InstructGPT, reports that its people preferred the answers of a model with 1.3 billion parameters to those of GPT-3 with 175 billion, a hundred times larger. Following instructions is not a matter of size alone.

**The Bradley-Terry model.** How do you train a network on "A is better than B"? Give each answer a score `r`. The chance that A wins is `sigmoid(r_A − r_B)`. Maximize the log of this chance over all comparisons. Only differences matter, so adding 5 to every score changes nothing.

**People disagree.** Two raters often disagree on a good share of pairs. That is the ceiling: a reward model cannot agree with people more often than people agree with each other. A reward model that is right in 75% of new pairs may be excellent.

**The leash.** If you push the model only towards higher scores, it finds the weak points of the reward model: answers that score high and are not good. So the training goal has a second part: a penalty for the distance (the KL divergence) from the starting model. The model may improve, but it must still sound like itself.

**Reward hacking.** Raters like answers that are long, confident and polite, a little more than they should. The reward model learns this habit with everything else. The more strongly you optimize against it, the more the habit grows: lists, repetitions, apologies, length. In real projects, this is checked by measuring the length of answers during training, and by letting people judge fresh samples now and then.

**Why it is hard.** You train four networks at once in PPO: the model, a copy as reference, the reward model, and a value model that estimates how good an answer will be. It costs memory, and it is unstable. Lessons 3 and 4 show two ways around this.

## Technical example

Invented comparisons with two features, helpfulness and length. The raters mostly follow helpfulness, and like length a little. Then the reward model picks the best of n answers.

```python
import numpy as np

rng = np.random.default_rng(0)
# Invented answers with two features: helpfulness and length. Raters mostly follow helpfulness,
# but also like longer answers a little.
a, b = rng.normal(size=(2, 3000, 2))
taste = 1.5 * (a[:, 0] - b[:, 0]) + 0.4 * (a[:, 1] - b[:, 1])
a_wins = rng.random(3000) < 1 / (1 + np.exp(-taste))
diff = np.where(a_wins[:, None], a - b, b - a)               # good minus bad

w = np.zeros(2)
for _ in range(2000):                                         # Bradley-Terry: maximize log sigmoid(r_good - r_bad)
    p = 1 / (1 + np.exp(-(diff @ w)))
    w += 0.5 * ((1 - p) @ diff) / len(diff)
print(f"learned reward = {w[0]:.2f} x helpfulness + {w[1]:.2f} x length")

answers = rng.normal(size=(1000, 64, 2))                     # 64 answers to each of 1,000 questions
for n in (1, 4, 16, 64):
    pick = (answers[:, :n] @ w).argmax(1)
    best = answers[np.arange(1000), pick]
    print(f"best of {n:>2} by the reward model: helpfulness {best[:, 0].mean():+.2f}, length {best[:, 1].mean():+.2f}")
truly = answers[np.arange(1000), answers[..., 0].argmax(1)]
print(f"best of 64 by real helpfulness:  helpfulness {truly[:, 0].mean():+.2f}, length {truly[:, 1].mean():+.2f}")
```

Running it prints:

```text
learned reward = 1.52 x helpfulness + 0.41 x length
best of  1 by the reward model: helpfulness -0.00, length +0.03
best of  4 by the reward model: helpfulness +1.04, length +0.24
best of 16 by the reward model: helpfulness +1.73, length +0.43
best of 64 by the reward model: helpfulness +2.31, length +0.55
best of 64 by real helpfulness:  helpfulness +2.38, length -0.02
```

The reward model learned the habit of the raters faithfully: 0.41 for length. With one answer, nothing happens. With the best of 64, the answers are clearly longer than those chosen by real helpfulness, and a little less helpful. Every bit of optimization pressure amplifies the error. This is best-of-n, the simplest optimization there is. RL pushes much harder.

## Real-life scenario

A company trains its support assistant with RLHF. The reward goes up for weeks. Customers start to complain: the answers have become three times longer, and begin with two sentences of apology. What if they had plotted the length of the answers next to the reward from the first day? They would have seen the length rise in step with the reward. They add a small penalty per token, retrain the reward model with pairs in which the shorter answer is better, and judge 200 fresh answers by hand every week.

## Common mistakes

- Trusting a rising reward without reading answers.
- Comparing the reward model's accuracy with 100% instead of with the agreement between people.
- Optimizing without a penalty for the distance from the start.
- A reward model that is much smaller or weaker than the model it judges.
- Ignoring length, the most common hack.

## Check yourself

1. Why does a reward model need only differences of scores?
2. Two raters agree on 72% of pairs. Your reward model has 74% accuracy. What do you suspect?
3. What if you remove the distance penalty from the RL goal?
4. Name two ways to detect reward hacking during training.
