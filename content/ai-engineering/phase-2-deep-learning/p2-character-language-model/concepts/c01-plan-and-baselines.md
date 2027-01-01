---
id: c01
title: "The plan: sixteen hours, three models, one question"
minutes: 30
---

## In plain words

Think of three people guessing the next letter of a word you are spelling out loud. The first only hears your last letter. The second remembers your last twelve. The third remembers sixty-four and can pick out which of them matter. You would expect the third to win, but by how much, and because of what? This project builds all three on the same text and measures each one against the others. Remember: the point is not the best model, but knowing what each step bought you.

## Concept

You will build a model that reads letters and writes the next one. It is the same idea as the large language models, a few million times smaller. You build it three times: a table that knows one letter back, a network that knows twelve, and a small transformer that knows sixty-four. The point is not the last model. The point is to know **what each step bought you**, in numbers that you can defend. That is why the order of work matters more than the final loss.

## Deep dive

**One interface for all.** All three models take `(B, T)` token numbers and return `(B, T, 65)` logits. Position `t` predicts character `t + 1` and may only look at positions up to `t`. If you keep to this, one training loop, one evaluation and one sampling function serve all of them, and the comparison is fair by construction.

**A plan.**

| Hours | Work | Done when |
|---|---|---|
| 1 | Data, one look at the text, the evaluation function | The loss of a model that knows nothing is `log(65)` |
| 1 | Bigram, and the training loop from your template | The checker accepts it |
| 1 | Baseline by counting: up to 4 characters back | You know the number that a network must beat |
| 3 | MLP over the last characters, with a small sweep | The loss is below 1.90 |
| 1 | Sampling with a temperature and a seed | Two runs give the same text |
| 5 | The transformer, piece by piece (see the next guide) | It memorizes one batch, and then learns |
| 2 | Three experiments that remove one piece each | A table with the price of each piece |
| 2 | Report, README, final run | The checker shows no failure |

**The scale.** Knowing nothing costs `log(65) = 4.17`. A table of single letters costs about 3.35, a bigram about 2.50. Below 1.3 on the test text you should not celebrate, but look for a leak. With only a million characters, a small model does not get there honestly.

**Count before you train.** How far do you get without any network? Count which letter follows each group of four letters, and mix in shorter groups when a group is rare. In my run this reached 1.76. It is a serious opponent: my MLP only tied with it.

**Validation for decisions, test for the end.** The three parts come from different places in the text. They are different plays, so the test loss is a little higher than the validation loss, even without overfitting. My transformer had 1.51 and 1.65. Compare models on the *same* part only.

**Small before large.** Every new model must first memorize one batch of 8 short pieces. It takes seconds and catches most mistakes. Then 300 steps, then the full run.

**Know your time.** Measure 50 steps and calculate the length of the full run, as in Module 2.7. My transformer needed about 5 to 6 minutes for 3,000 steps on two CPU cores. If yours needs an hour, find out why before you wait.

## Technical example

The first two lines of your evaluation, checked against numbers that you can calculate yourself.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import math
import torch
import torch.nn.functional as F

V = 65
print("knows nothing:", round(math.log(V), 2))
for loss in (4.17, 2.50, 1.76, 1.65):
    print(f"loss {loss:.2f}: as uncertain as a choice among {math.exp(loss):4.1f} letters")

x = torch.randint(0, V, (4, 64), generator=torch.Generator().manual_seed(0))
flat = torch.zeros(4, 64, V)                                            # a model without any opinion
print("measured:", round(F.cross_entropy(flat[:, :-1].flatten(0, 1), x[:, 1:].flatten()).item(), 2))
cheat = F.one_hot(x, V).float() * 20                                    # answers with the letter it is reading
print("copying the input, wrong targets:", round(F.cross_entropy(cheat.flatten(0, 1), x.flatten()).item(), 2),
      "| right targets:", round(F.cross_entropy(cheat[:, :-1].flatten(0, 1), x[:, 1:].flatten()).item(), 1))
```

Running it prints:

```text
knows nothing: 4.17
loss 4.17: as uncertain as a choice among 64.7 letters
loss 2.50: as uncertain as a choice among 12.2 letters
loss 1.76: as uncertain as a choice among  5.8 letters
loss 1.65: as uncertain as a choice among  5.2 letters
measured: 4.17
copying the input, wrong targets: 0.0 | right targets: 19.4
```

The last line is a mistake that everybody makes once. If the targets are not moved by one place, a model that only copies looks perfect. If your loss falls to almost 0 in the first minute, check this first.

## Real-life scenario

Two people get this task. The first starts with the transformer, because it is the interesting part. After ten hours it reaches 2.4, and he cannot say whether this is good. What if he had built the bigram first? He would know that 2.5 needs no network at all, and that his transformer has a bug. The second has the bigram and the counting baseline after three hours. When her transformer stops at 2.4, she knows within a minute that something is wrong, looks at what the model can see, and finds a wrong axis in the attention.

## Common mistakes

- Starting with the last model.
- A different evaluation for each model.
- Comparing a validation loss with a test loss.
- Tuning on the test text because "it is only a project".
- Leaving the report for the last half hour.

## Check yourself

1. Your bigram has a loss of 2.9 after training. Is this a slow start or a bug? How do you find out in one minute?
2. Why does the same model have different losses on the validation and on the test text, without overfitting?
3. What if a classmate reports a loss of 0.9 with a tiny model? Name two likely causes.
4. Which number does your MLP have to beat before you may call it useful?
