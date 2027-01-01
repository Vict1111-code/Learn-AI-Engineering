---
id: c02
title: "Reading the symptoms: what a loss curve tells you"
minutes: 60
---

## In plain words

When your car makes a strange noise, a good mechanic does not replace parts at random. They listen: is it a squeal when braking, a knock when starting, smoke from the back? Each sound points to a few likely causes. A broken network gives no error message, but it makes "noises" too: a loss that stays flat, one that jumps, a validation score that is too good. Learn which noise goes with which cause, and the quickest way to tell the causes apart. Remember: the curves do not name the bug, they tell you where to look first.

## Concept

A broken web page shows an error. A broken network shows a slightly worse number. That is why debugging networks feels hard: they **fail silently**. But they do leave traces. The loss curve, the gradient norm and a few counts are like temperature and pulse: they do not give you the diagnosis, but they tell you where to look. This lesson connects each symptom to its usual causes, and to the *cheapest test* that separates them.

## Deep dive

**Know the healthy picture.** The first loss is close to `log(k)`. It falls quickly, then slowly. Validation follows training with a small gap. The gradient norm is steady or falls gently. Write these numbers down for a run that works. They are your reference.

**The table.** Print it and hang it next to your screen.

| Symptom | Usual causes | Cheapest test |
|---|---|---|
| Flat from the start at `log(k)` | The optimizer holds other weights, the learning rate is tiny, a `detach`, all inputs zero | Did any weight change after one step? |
| First loss far above `log(k)` | Last layer too large, raw inputs not scaled | Print the logits |
| Falls, then stops high | Double softmax, activation on the last layer, wrong shapes in the loss | Can it memorize 10 examples? |
| `nan` at once | Division by zero, `log(0)`, `nan` in the data | Check the inputs, then layer by layer |
| `nan` after hours | Exploding gradients, a strange batch, `float16` overflow | Look at the gradient norm before it |
| Explodes | Learning rate too high, `sum` instead of `mean`, no clipping | Divide the learning rate by 10 |
| Saw-tooth with a fixed rhythm | Data not shuffled, one strange file | Does the rhythm match the epoch? |
| Training good, validation bad | Overfitting, or different preprocessing | Evaluate the *training* data with the validation code |
| Validation too good | A leak, repeated rows, a trivial split | Train on random labels |
| Good offline, bad in production | Preprocessing, `eval()`, other data | Send one training row through production |

**The most valuable line is the one about validation.** "Training good, validation bad" has two very different causes. Run the *training* data through your *validation* code. If the score is bad there as well, you do not have overfitting. You have a bug in the evaluation path.

**The random label test.** Shuffle the labels of the training set and train again. Validation must fall to guessing. If it does not, information about the answer reaches the model by another way.

**The zero input test.** Replace all inputs by zeros and train. This gives the score of a model that sees nothing. If your real model is not clearly better, it has not learned to use the inputs.

**Log more than the loss.** Per step: loss, learning rate, gradient norm. Per epoch: validation loss and score, the share of dead neurons, and the size of the update compared with the size of the weights. Around 0.001 is a common healthy value for the last one. Far above, the training is wild. Far below, nothing happens.

**Use a logarithmic axis for the loss.** On a normal axis everything after the first minute looks flat.

**Smooth, but keep the raw line.** A moving average shows the trend. The raw line shows the spikes, and the spikes are often the story.

## Technical example

One healthy run and four sick ones, on the same data. We print the training loss at five moments, plus a second number that gives the cause away.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import math
import torch
import torch.nn.functional as F
from torch import nn

g = torch.Generator().manual_seed(0)
centres = 2 * torch.randn(4, 8, generator=g)
y = torch.randint(0, 4, (600,), generator=g)
X = centres[y] + torch.randn(600, 8, generator=g)

def run(sick=None, steps=200):
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(8, 32), nn.ReLU(), nn.Linear(32, 4))
    optimizer = torch.optim.SGD(model.parameters(), lr=5.0 if sick == "learning rate" else 0.1)
    if sick == "wrong weights":                      # the model is rebuilt after the optimizer was made
        model = nn.Sequential(nn.Linear(8, 32), nn.ReLU(), nn.Linear(32, 4))
    start, losses, norms = model[0].weight.detach().clone(), [], []
    for _ in range(steps):
        out = model(X)
        if sick == "double softmax":
            out = out.softmax(dim=1)
        loss = F.cross_entropy(out, y)
        if sick != "not zeroed":
            optimizer.zero_grad()
        model.zero_grad() if sick == "wrong weights" else None
        loss.backward()
        norms.append(math.sqrt(sum((p.grad ** 2).sum().item() for p in model.parameters())))
        optimizer.step()
        losses.append(loss.item())
    moved = ((model[0].weight - start).norm() / start.norm()).item()
    return losses, max(norms), moved

print(f"{'log(4) = 1.39':<16}{'step 1':>8}{'2':>8}{'10':>12}{'50':>8}{'200':>8}{'largest norm':>15}{'weights moved':>15}")
for sick in (None, "wrong weights", "double softmax", "not zeroed", "learning rate"):
    losses, norm, moved = run(sick)
    print(f"{sick or 'healthy':<16}" + "".join(f"{losses[i]:>{w}.2f}" for i, w in ((0, 8), (1, 8), (9, 12), (49, 8), (199, 8)))
          + f"{norm:>15.1f}" + (f"{moved:>15.0%}" if moved < 100 else f"{'enormous':>15}"))
```

Running it prints something close to this:

```
log(4) = 1.39     step 1       2          10      50     200   largest norm  weights moved
healthy             1.39    1.12        0.44    0.11    0.06            1.7            52%
wrong weights       1.25    1.25        1.25    1.25    1.25            1.8             0%
double softmax      1.37    1.36        1.22    0.86    0.78            0.4            46%
not zeroed          1.39    1.12        0.15    0.21    0.39            6.4          1780%
learning rate       1.39    8.90 18713116.00    0.80    0.80        75821.8       enormous
```

Compare the lines the way a doctor would. *Wrong weights*: the loss is not only flat, it is exactly the same number, and the weights moved by 0%. *Double softmax*: it learns, but creeps toward a floor of 0.74 that no training can break. *Not zeroed*: it learns fast and then gets worse again, and the weights have moved much too far. *Learning rate*: the loss jumps to 8.9 at step 2 and to more than 18 million by step 10, and the network never recovers.

Now look only at the last loss of the second and the fourth sick run: 0.78 and 0.80. Almost the same number, and completely different diseases. The gradient norm tells them apart at once: 0.4 against more than 75,000. This is why you log more than the loss.

## Real-life scenario

A fraud model reaches 99.9% on validation after one epoch. The team celebrates and books a demo. What if somebody runs the random label test before the demo? With shuffled labels, validation still says 97%. Impossible, unless the model can recognize the *rows*. It turns out that customers have several transactions, that the split was made by transaction, and that the shuffling was done per customer. The model had memorized customers. After a split by customer, the honest score is 91%. The demo is moved by a week, and it is a good demo.

## Common mistakes

- Changing the learning rate as the answer to everything.
- Calling every gap between training and validation "overfitting".
- Looking only at the last value of a curve.
- Celebrating results that are too good.
- Having no numbers from a healthy run to compare with.

## Check yourself

1. The loss stands at exactly 0.6931 for a yes/no problem. What do you know, and what do you test first?
2. Training accuracy 98%, validation 60%. Which experiment tells overfitting from an evaluation bug?
3. What if the random label test gives 25% on four classes? What does it prove, and what does it not prove?
4. A curve has a small spike every 157 steps. The dataset has 5,000 rows and the batch size is 32. What do you suspect?
