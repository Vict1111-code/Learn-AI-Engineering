---
id: c01
title: "Regularization: brakes against memorizing"
minutes: 60
---

## In plain words

A student who memorises last year's exam paper word for word scores 100 on that paper and fails the real exam. A network can do the same with its training examples. Regularization is a set of house rules that make memorising harder: cover some of the notes at random (dropout), keep the answers short and simple (weight decay), and stop revising when the practice test stops improving (early stopping). These rules help a little. More and better practice questions help much more. Remember: regularization makes memorising harder, but only good data teaches the real pattern.

## Concept

A large network can learn its training examples by heart, wrong labels included. That looks like success in training and fails on new data. **Regularization** is everything that makes memorizing harder, so that the network prefers simple patterns: dropout, weight decay, augmentation, early stopping. These tools are useful, and they are oversold. The strongest regularizer has always been the same: more and better data. This lesson teaches you the tools *and* their real size.

## Deep dive

**Is it overfitting at all?** Only if the training loss is low and the validation loss is clearly higher, or rising. If both are high, the model has not learned enough, and regularization makes it worse. Check this first. Many people add dropout to a model that cannot even learn its training data.

**The order that saves time.** First make the model large enough to overfit. This proves that the code works. Then regularize until the validation score stops improving.

**More data.** Collect more, label better, use a pretrained model. Always estimate what this costs before you spend a week on the other tools.

**Augmentation.** New examples from old ones, as in Module 2.4. It is almost like more data, if the changes are realistic.

**Early stopping.** Keep the weights of the epoch with the best validation loss. It costs nothing. You already do it in your template.

**Weight decay.** Pull all weights a little toward zero in every step. Use `AdamW` with values from 0.01 to 0.1, and leave out biases and normalization scales.

**Dropout.** In training, set a random part of the values to zero, so that no neuron can rely on one particular other neuron. Multiply the rest by `1 / (1 - p)` so that the average stays the same. In prediction it is switched off, and this is why `model.eval()` matters. Typical values are 0.1 in large models and up to 0.5 in small dense layers.

**Label smoothing.** Ask for 95% instead of 100% certainty. This keeps the model from becoming extremely confident. It can make the probabilities better or worse, so check the calibration.

**A smaller model?** It seems logical, but it often does not help. Large models with early stopping frequently generalize *better* than small ones. Choose the size by validation, not by a rule.

**Regularization fights the training loss.** With dropout on, the training loss is measured with half of the network missing. It can be *higher* than the validation loss. That is normal, and not a sign of a leak.

**One at a time.** Add one brake, measure with several seeds, keep it or remove it. Five brakes at once cost you the knowledge of which one helped.

## Technical example

Digits again, in two situations. First: only 100 training images, all labelled correctly. Second: 500 images, but 40% of the labels were replaced at random. In each, the same large network with different brakes. Test accuracy, mean over 3 seeds.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import copy
import torch
import torch.nn.functional as F
from sklearn.datasets import load_digits
from torch import nn

X, y = load_digits(return_X_y=True)
X, y = torch.tensor(X / 16, dtype=torch.float32), torch.tensor(y)

def run(seed, n, wrong=0.0, dropout=0.0, decay=0.0, noise=0.0, early=False, steps=500):
    g = torch.Generator().manual_seed(seed)
    order = torch.randperm(len(y), generator=g)
    train, val, test = order[:n], order[1000:1100], order[1100:]
    labels = y[train].clone()
    bad = torch.rand(n, generator=g) < wrong
    labels[bad] = torch.randint(0, 10, (int(bad.sum()),), generator=g)       # some are right by chance
    torch.manual_seed(seed)
    model = nn.Sequential(nn.Linear(64, 256), nn.ReLU(), nn.Dropout(dropout),
                          nn.Linear(256, 256), nn.ReLU(), nn.Dropout(dropout), nn.Linear(256, 10))
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=decay)
    best = (float("inf"), None)
    for step in range(steps):
        x = X[train] + noise * torch.randn(n, 64)
        optimizer.zero_grad()
        F.cross_entropy(model(x), labels).backward()
        optimizer.step()
        if early and step % 10 == 0:
            model.eval()
            with torch.no_grad():
                loss = F.cross_entropy(model(X[val]), y[val]).item()
            model.train()
            if loss < best[0]:
                best = (loss, copy.deepcopy(model.state_dict()))
    if early:
        model.load_state_dict(best[1])
    model.eval()
    return (model(X[test]).argmax(dim=1) == y[test]).float().mean().item()

print("                     100 clean images   500 images, 40% wrong labels")
for name, kw in (("nothing", {}), ("dropout 0.5", {"dropout": 0.5}), ("weight decay 3", {"decay": 3.0}),
                 ("noise on the images", {"noise": 0.2}), ("early stopping", {"early": True})):
    a = sum(run(s, 100, **kw) for s in range(3)) / 3
    b = sum(run(s, 500, wrong=0.4, **kw) for s in range(3)) / 3
    print(f"{name:<20} {a:>16.2f}   {b:>28.2f}")
print(f"{'10 times more images':<20} {sum(run(s, 1000) for s in range(3)) / 3:>16.2f}")
```

Running it prints something close to this:

```
                     100 clean images   500 images, 40% wrong labels
nothing                          0.90                           0.66
dropout 0.5                      0.90                           0.81
weight decay 3                   0.89                           0.72
noise on the images              0.91                           0.82
early stopping                   0.90                           0.90
10 times more images             0.97
```

Read the first column: with clean labels, no brake changes the accuracy much. Ten times the data does. Now the second column: with wrong labels, the network without a brake learns the mistakes by heart, and every brake helps a lot. Early stopping wins, because networks learn the common patterns first and the exceptions later. It uses 100 clean validation images here, which you also have to pay for.

The lesson is not "regularization is useless" or "always use dropout". It is: **the gain depends on what is wrong with your data, so measure it.**

## Real-life scenario

A team has 3,000 labelled reviews and a training accuracy of 100%, against 81% on validation. For two weeks they try dropout values, weight decay and label smoothing, and reach 82%. What if they had plotted the validation score for 500, 1,000, 2,000 and 3,000 examples first? The line is still climbing steeply at the end. Two days of labelling bring 2,000 more examples and 87%. The plot takes one hour. It is called a *learning curve*, and it answers the most expensive question in the project: more data, or a better model?

## Common mistakes

- Adding dropout to a model that does not even fit its training data.
- Changing five settings at once.
- Leaving dropout on during evaluation.
- Judging a brake with one seed when its effect is smaller than the spread.
- Tuning for weeks without drawing a learning curve.

## Check yourself

1. Training loss 1.9, validation loss 2.0, guessing costs 2.3. Which brake do you add?
2. Why can the training loss be higher than the validation loss when dropout is on?
3. What if you use early stopping without a separate test set? What is wrong with the best validation score?
4. In the table above, why does early stopping help so much more in the second column?
