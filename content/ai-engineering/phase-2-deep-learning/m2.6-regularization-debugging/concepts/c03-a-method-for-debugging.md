---
id: c03
title: "A method: from 'it does not work' to the line with the bug"
minutes: 60
---

## In plain words

If the lights in a new house do not work, an electrician does not rewire everything. They test one bulb in one socket, then one room, then the next, until the fault shows itself. Debugging a network works the same way. Start with something so small it must work, such as one batch the model should learn by heart, and add one piece at a time. When it breaks, the last piece you added is the suspect. Remember: change one thing at a time, and check before you change the next.

## Concept

When a network does not work, most people start turning knobs: another learning rate, another optimizer, one more layer. Sometimes the number improves, and the bug stays. Professionals do something less exciting and much faster. They start from something so small that it *must* work, and add one piece at a time. When it breaks, the last piece is guilty. This lesson gives you that path, and five checks that take less than a minute together.

## Deep dive

**Before training: look at the data.** Not at the file, but at the batch *as it enters the model*, after all your preprocessing. Print shapes, types, minimum, maximum and mean, and look at a few examples with their labels. More bugs are found here than anywhere else.

**The five checks,** in this order:

1. **The first loss** is close to `log(k)`, or to the variance of `y` for a number.
2. **It can memorize one small batch.** Take 10 to 20 examples and train until the loss is almost 0. If this fails, there is a bug in the model, the loss or the optimizer. More data and more time will not help.
3. **Every weight receives a gradient.** One backward pass, then list the parameters whose gradient is `None` or zero.
4. **Rows do not influence each other.** Take the output of row 0 and ask autograd which inputs it depends on. In prediction mode it must be row 0 only.
5. **The full loop runs to the end** on 1% of the data, with validation, saving and loading.

You write all five in Exercise E04.

**Then grow slowly.** Simple model, no augmentation, no schedule, a fixed seed. Get a baseline. Add *one* thing, and keep it only if it helps by more than the spread between seeds. This feels slow and is not. Finding a bug among ten new things takes days.

**Cut the problem in half.** When something broke between Monday and Friday, do not read everything. Go back to the version of Monday, check that it works, and test the version in the middle. With 30 commits you need five tests. `git bisect` does this for you. It only works if you commit often and log your runs with the commit number, as in Module 1.6.

**Swap, do not stare.** Replace one part by something you trust: your model by a linear one, your loader by random tensors with a simple rule, your loss by the one from PyTorch. If the problem disappears, it lives in the part you replaced.

**Make a prediction first.** Before each experiment, write one line: "if the cause is A, I will see X. If it is B, I will see Y." If both would give the same result, do not run it. This habit is the difference between testing and hoping.

**Keep a log.** Time, what you believed, what you did, what you saw. After an hour your memory is unreliable. The log is also the raw material for your playbook, this module's project.

**When you are stuck,** explain the problem to somebody, or to a language model, as precisely as in a bug report: expected, observed, smallest example, already excluded. Very often you find the bug while writing. If a model suggests a cause, treat it as a hypothesis, and test it like your own.

**Then write a test,** so that this bug can never come back in silence.

## Technical example

A colleague's model is disappointing on a four-class problem. "Probably too little data," he says. We run three of the checks.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import math
import torch
import torch.nn.functional as F
from torch import nn

g = torch.Generator().manual_seed(0)
X = torch.randn(2000, 8, generator=g)
y = 2 * (X[:, 0] * X[:, 1] > 0).long() + (X[:, 2] * X[:, 3] > 0).long()       # four classes, no straight lines

class Colleague(nn.Module):
    def __init__(self, repaired=False):
        super().__init__()
        self.repaired = repaired
        self.first, self.second, self.out = nn.Linear(8, 16), nn.Linear(16, 32), nn.Linear(32, 4)

    def forward(self, x):
        h = torch.relu(self.first(x))
        h = torch.relu(self.second(h if self.repaired else h.detach()))        # "saves memory", said the comment
        if not self.repaired:
            h = h - h.mean()                                                   # over the rows as well!
        return self.out(h)

def accuracy_after_training(model):
    optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
    for _ in range(400):
        optimizer.zero_grad()
        F.cross_entropy(model(X[:1000]), y[:1000]).backward()
        optimizer.step()
    return (model(X[1000:]).argmax(dim=1) == y[1000:]).float().mean().item()

for repaired in (False, True):
    torch.manual_seed(0)
    model = Colleague(repaired)
    print("repaired" if repaired else "as found")
    print(f"  1. first loss {F.cross_entropy(model(X), y).item():.2f}, expected about {math.log(4):.2f}")
    F.cross_entropy(model(X), y).backward()
    print("  2. no gradient:", [n for n, p in model.named_parameters() if p.grad is None] or "none")
    model.zero_grad()
    Z = X[:16].clone().requires_grad_(True)
    model(Z)[0].sum().backward()
    print("  3. the output of row 0 depends on", int((Z.grad.abs().sum(dim=1) > 0).sum()) if Z.grad is not None else 0, "rows")
    print(f"  after training: {accuracy_after_training(model):.2f}")
```

Running it prints:

```text
as found
  1. first loss 1.40, expected about 1.39
  2. no gradient: ['first.weight', 'first.bias']
  3. the output of row 0 depends on 0 rows
  after training: 0.65
repaired
  1. first loss 1.39, expected about 1.39
  2. no gradient: none
  3. the output of row 0 depends on 1 rows
  after training: 0.94
```

The first check is fine, and that is typical: no single check finds everything. The second shows a layer that is never trained. The third is subtle. For the output of row 0, the gradient reaches **no** row of the input, because the `detach` cuts the road. After you remove it, check 3 would report 16 rows, because of the mean over the whole batch. Two bugs, neither with an error message, found in a second. After the repair the accuracy goes from 0.65 to 0.94, on the same data.

## Real-life scenario

A new version of a speech model is 4 points worse than the old one. Between them lie 60 commits by five people. In the meeting, everybody has a theory. What if they stop talking and cut the range in half? Commit 30 is good, 45 is bad, 37 is good, 41 is bad, 39 is bad, 38 is good. Six short runs, two hours. Commit 39 says "minor cleanup". It changed the order of two preprocessing steps. Nobody's theory had been close.

## Common mistakes

- Turning knobs before checking the code.
- Adding several things at the same time.
- Skipping the memorizing test "because the model is standard".
- Running experiments whose result cannot decide anything.
- Fixing the bug and not writing the test.

## Check yourself

1. The model cannot memorize 10 examples. Name three places where you look, in order.
2. Which of the five checks would have caught a missing `optimizer.step()`?
3. What if the model memorizes one batch perfectly but does not learn on the full data? Name two possible reasons.
4. You have 100 commits between a good and a bad version. How many runs do you need at most?
