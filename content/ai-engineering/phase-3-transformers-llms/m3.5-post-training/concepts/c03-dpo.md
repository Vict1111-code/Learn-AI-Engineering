---
id: c03
title: "DPO: learning from pairs without a reward model"
minutes: 70
---

## In plain words

A tailor learns faster from "this suit is better than that one" than from a score out of ten. DPO uses exactly such pairs, and skips the helper judge of lesson 2: it nudges the model to make the better answer a little more likely and the worse one a little less likely. A leash keeps the model close to where it started, so that it does not forget everything else while chasing the pairs. Remember: DPO learns from pairs directly, and the leash decides how far it may move.

## Concept

RLHF needs a reward model, a reinforcement learning algorithm, and a lot of care. **Direct preference optimization** (DPO) reaches a similar goal with one loss. Its authors start from the RLHF goal, a high reward and a small distance from the starting model, and show that its best solution can be written down directly. Then the reward model disappears: what is left is a loss on pairs that looks like a classification problem. Its authors call it stable and computationally light, and it needs no sampling from the model during training.

## Deep dive

**The loss.** For each pair, one better and one worse answer, compare four numbers: how likely the model finds each answer, and how likely a frozen copy of the starting model, the **reference**, finds them.

`h = beta · [(log π(good) − log π_ref(good)) − (log π(bad) − log π_ref(bad))]`

and the loss is `−log sigmoid(h)`. In words: make the good answer *more* likely than before, by more than the bad one. `beta · (log π − log π_ref)` is called the **implicit reward**.

**Why the reference?** Without it, the easiest way to win is to make the bad answer impossible, with all the damage that this can do elsewhere. With it, only the *change* counts.

**beta is the leash.** With a large beta, a small change already gives a large margin, and the loss is soon satisfied. With a small beta, the model must move far before it is satisfied. But beta is not the only leash: the learning rate and the number of steps decide how far the model can move at all.

**My measurement.** The same 1,042 pairs as in lesson 1, 150 steps of 32 pairs each, one seed, judged on 400 new prompts:

| Method | Learning rate | `<unk>` per 100 words | Validation loss without `<unk>` | Distance from the base model (KL per token) |
|---|---|---|---|---|
| base model | | 2.65 | 3.881 | 0 |
| SFT on the better answers | 0.00001 | 1.70 | 3.880 | 0.004 |
| SFT on the better answers | 0.0001 | 0.83 | 4.003 | 0.111 |
| DPO, beta 0.1 | 0.00001 | **0.59** | **3.883** | 0.022 |
| DPO, beta 0.5 | 0.00001 | 0.92 | 3.877 | 0.014 |
| DPO, beta 0.1, plus the SFT loss | 0.00001 | 0.92 | 3.878 | 0.011 |
| DPO, beta 0.1 | 0.0001 | 0.00 | 4.431 | 1.093 |

What it says:

- At the same learning rate, **DPO removed much more of the habit than SFT, at the same cost**: 0.59 against 1.70, and the loss on the rest of the text did not change. SFT only learns from the good answer. DPO also learns what to avoid.
- **The last line is a warning.** The habit is gone completely, the reward accuracy was 100%, the loss looked perfect. And the model is broken: its loss is 0.55 higher, and it writes "reachuted optimism of their house as good sception". The training numbers of DPO do not show this. Only measurements outside the pairs do.
- **A larger beta and an added SFT loss both kept the model closer** to the start (0.014 and 0.011), and both removed less.

These are numbers from one seed on a small model. The differences between the four lines with a learning rate of 0.00001 are small. The difference to the last line is not.

**What DPO cannot do.** It only learns from the pairs it gets. If they are old answers of another model, it learns to prefer among *those*. Online methods, which write new answers during training and judge them, often do better, at a higher cost. And DPO can lower the probability of the good answer too, as long as the bad one falls faster. Watch both.

## Technical example

One question, four possible answers, one pair: answer 0 is better than answer 1. The same 300 steps with three values of beta.

```python
import numpy as np

def log_softmax(t):
    return t - np.log(np.exp(t - t.max()).sum()) - t.max()

# One question, four possible answers. People said: answer 0 is better than answer 1.
for beta in (0.05, 0.5, 2.0):
    scores = np.zeros(4)                                   # the model; the reference is the same at the start
    ref = log_softmax(scores)
    for _ in range(300):
        logp = log_softmax(scores)
        h = beta * ((logp[0] - ref[0]) - (logp[1] - ref[1]))
        weight = beta / (1 + np.exp(h))                    # beta * sigmoid(-h)
        scores += 0.5 * weight * (np.eye(4)[0] - np.eye(4)[1])
    p = np.exp(log_softmax(scores))
    kl = (p * np.log(p / 0.25)).sum()
    print(f"beta {beta:<4}  probabilities {np.round(p, 3)}  loss {np.log1p(np.exp(-h)):.3f}  distance from the start {kl:.3f}")
```

Running it prints:

```text
beta 0.05  probabilities [0.938 0.001 0.031 0.031]  loss 0.537  distance from the start 1.106
beta 0.5   probabilities [0.973 0.    0.013 0.013]  loss 0.014  distance from the start 1.242
beta 2.0   probabilities [0.731 0.021 0.124 0.124]  loss 0.001  distance from the start 0.558
```

With beta 0.05, the loss is still 0.54 after 300 steps, and the model keeps moving. With 2.0, the loss is almost zero, and the model has moved only half as far as with 0.5. Answers 2 and 3 were never compared, and yet their share changes. Every preference about some answers moves the others too.

## Real-life scenario

A team has 10,000 pairs from their app, in which users liked one of two answers better. They train with DPO for three epochs. The DPO loss falls beautifully, the accuracy of the implicit reward reaches 98%. In use, the model has become strange: some answers are cut off, others repeat a sentence. What if they had measured, after each epoch, the loss on a fixed text and the length of fresh answers? After the first epoch, everything was still fine. They keep that checkpoint, lower the learning rate, and add a set of fresh answers that people judge by hand.

## Common mistakes

- Judging DPO by its training loss and accuracy.
- Too large a learning rate, or too many epochs.
- A reference model that is not the exact starting point.
- Pairs in which the good and the bad answer differ in length, so that the model learns length.
- Forgetting that the cost must be measured on text where the behaviour does not matter.

## Check yourself

1. What does the model gain if it makes the bad answer much less likely while the good one stays the same?
2. Why did the run with the larger learning rate look perfect during training?
3. What if the reference model is not frozen, but trained along with the model?
4. Your pairs come from last year's model. What can DPO not teach your model with them?
