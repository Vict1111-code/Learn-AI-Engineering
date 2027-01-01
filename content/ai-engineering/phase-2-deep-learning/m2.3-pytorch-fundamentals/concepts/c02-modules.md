---
id: c02
title: "nn.Module: building models that know their own parts"
minutes: 60
---

## In plain words

A good store keeper has an inventory book, and everything in the store is written in it. When the owner asks to count the stock, move it to a new shop, or take a photo of it for insurance, the book makes that easy. An `nn.Module` is that inventory book for a model: it lists every weight, so training, saving and moving work without extra effort. But goods left in an unmarked box at the back are never counted and never moved. The one thing to remember: a weight that is not registered is a weight that is never trained.

## Concept

A model needs to keep track of its weights: to train them, move them to a GPU, save them and switch between training and prediction. `nn.Module` does this bookkeeping. You create the parts in `__init__`, describe the calculation in `forward`, and PyTorch finds every weight inside, however deeply it is nested. The catch: it only finds the parts you register in the way it expects. A part it cannot see is never trained, and nobody tells you.

## Deep dive

**The smallest useful model:**

`class Net(nn.Module)`, then in `__init__` call `super().__init__()` first and assign layers to `self`, and in `forward(self, x)` return the result.

Call the model as `model(x)`, not `model.forward(x)`. The first also runs hooks that other tools rely on.

**What gets registered.** Three things, when assigned to `self`:

- another `nn.Module`, such as a layer
- an `nn.Parameter`, a tensor that should be trained
- a **buffer**, `self.register_buffer("mean", tensor)`: saved and moved with the model, but not trained. Normalization statistics belong here

A plain tensor on `self` is *not* registered. It stays on the CPU when the model moves, and it is missing from the saved file.

**Lists hide layers.** `self.layers = [nn.Linear(...), ...]` is an ordinary Python list, and PyTorch does not look inside. Use `nn.ModuleList` or `nn.Sequential`. For dictionaries there is `nn.ModuleDict`.

**Count the parameters, always.** `sum(p.numel() for p in model.parameters())`. Work out the number on paper as in Module 2.1 and compare. If they differ, something is missing or doubled. It takes ten seconds and finds the list bug every time.

**Create layers in `__init__`, not in `forward`.** A layer made inside `forward` gets new random weights on every call.

**Do not put softmax at the end.** Return logits. `CrossEntropyLoss` wants them, as you saw in Module 2.1. Turn them into probabilities only for display.

**Modes.** `model.train()` and `model.eval()` switch dropout and BatchNorm. They do *not* switch off gradients. That is the job of `torch.no_grad()` or `torch.inference_mode()`. For prediction you need both.

**Small parts, then a whole.** Write a `Block` with one job and test its output shape. Then stack blocks. Every large model you will read is built this way. The names you choose become the names in the saved file, such as `blocks.3.norm.weight`, so choose them well.

**Starting weights and seeds.** Layers start with sensible random weights. For a repeatable experiment call `torch.manual_seed(0)` *before* you build the model. Some GPU operations still give slightly different results from run to run, so do not promise identical results on every machine.

## Technical example

The list bug. Both models run without errors, and both improve.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch
from torch import nn

class Net(nn.Module):
    def __init__(self, sizes, registered):
        super().__init__()
        layers = [nn.Linear(a, b) for a, b in zip(sizes, sizes[1:])]
        self.layers = nn.ModuleList(layers) if registered else layers     # the only difference
        self.head = nn.Linear(sizes[-1], 2)

    def forward(self, x):                       # (B, 2) -> (B, 2)
        for layer in self.layers:
            x = torch.tanh(layer(x))
        return self.head(x)

torch.manual_seed(0)
X = torch.randn(500, 2)
y = (X.norm(dim=1) > 1.18).long()               # inside or outside a circle

for registered in (True, False):
    torch.manual_seed(1)
    model = Net([2, 8, 8], registered)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.02)
    for _ in range(300):
        loss = nn.functional.cross_entropy(model(X), y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    accuracy = (model(X).argmax(dim=1) == y).float().mean().item()
    n = sum(p.numel() for p in model.parameters())
    print(f"{'ModuleList' if registered else 'plain list':<11} parameters: {n:>3}   saved tensors: {len(model.state_dict())}   accuracy: {accuracy:.2f}")
print("on paper:", 2 * 8 + 8 + 8 * 8 + 8 + 8 * 2 + 2)
```

Running it prints:

```text
ModuleList  parameters: 114   saved tensors: 6   accuracy: 1.00
plain list  parameters:  18   saved tensors: 2   accuracy: 0.73
on paper: 114
```

With the plain list, only the last layer was trained, on top of random features that never changed. The accuracy suffers but does not look absurd. The parameter count, 18 instead of 114, gives it away immediately. Worse, the saved file would not contain the hidden layers at all, so after loading, the model would be random again.

## Real-life scenario

A startup trains a chatbot component for a week and saves it with `model.state_dict()`. The demo on the training machine is good. On the server the answers are nonsense. What if they had loaded the file into a new model *on the training machine* first? They would have seen the same nonsense in one minute. Two adapter layers were kept in a Python list, so they were never saved. The week is lost. Their new rule: every training script ends by loading its own file into a fresh model and comparing one prediction.

## Common mistakes

- Layers in a plain list or dictionary.
- Forgetting `super().__init__()`.
- Creating layers inside `forward`.
- A constant tensor on `self` instead of a buffer.
- Thinking that `eval()` turns off gradients.

## Check yourself

1. How many parameters should `nn.Linear(100, 10)` have, and `nn.Linear(100, 10, bias=False)`?
2. Where do you store the mean and standard deviation of the inputs so that they travel with the model?
3. What if you create a `nn.Dropout` inside `forward` every time? Does `eval()` still work for it?
4. Your model has 3 million parameters on paper and 1.2 million in PyTorch. What do you look for?
