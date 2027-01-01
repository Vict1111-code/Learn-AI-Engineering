---
id: c04
title: "The training loop, and coming back after a crash"
minutes: 75
---

## In plain words

Cooking a big pot of soup follows the same steps every time: taste, adjust, stir, wait, taste again. A training loop is that routine written down: show a batch, measure the mistake, find the blame, adjust the weights, repeat. If the power goes off in the middle, you want to continue with the same pot, the same fire and the same notes, not start over with a different recipe. A checkpoint is a photo of everything in the kitchen at that moment. The one thing to remember: save the whole kitchen, not only the pot, so that a restart changes nothing.

## Concept

PyTorch gives you no `fit()` method. You write the loop yourself, about thirty lines, and that is a gift: when something goes wrong, there is no hidden machinery. The loop is almost the same in every project, from a toy to a language model. In this lesson you learn the standard form, the few places where people slip, and how to save a run so that it can continue as if nothing had happened.

## Deep dive

**The five lines, in PyTorch:**

1. `out = model(x)`
2. `loss = loss_fn(out, y)`
3. `optimizer.zero_grad()`
4. `loss.backward()`
5. `optimizer.step()`

Add what you learned in Module 2.2: clip between 4 and 5, and call `scheduler.step()` after 5.

**Two loops, two modes.** The training function calls `model.train()`. The evaluation function calls `model.eval()` and runs under `torch.no_grad()`. Set the mode *inside* each function. Do not rely on the caller.

**Average by examples.** `loss_fn` returns the mean of a batch. Multiply by the batch size, add up, and divide by the total. Otherwise a last batch of 8 counts as much as a batch of 64.

**Take numbers, not tensors.** Use `loss.item()` for logging. Keeping the tensor keeps its graph, as you saw with your own engine.

**Keep the best, not the last.** Watch the validation loss and keep a **copy** of the best weights. `model.state_dict()` is not a copy. It points at the live weights. Use `copy.deepcopy` or save to disk. *Early stopping* ends the run after several epochs without improvement. Because you choose the best epoch by its validation score, that score is slightly too optimistic. The test set stays for the end.

**Before the long run, a short one.** First, can the model memorize one batch? The loss should go almost to zero. If not, there is a bug, and more data will not help. Second, run two epochs on 1% of the data *including* validation and saving. Crashes love to happen after the first epoch, when the saving code runs for the first time.

**What belongs in a checkpoint.** To *use* a model, you need the weights, the configuration to rebuild it, and the preprocessing: means, vocabulary, class names. To *continue* training you also need the optimizer state, the scheduler, the epoch, and the random states. Without the optimizer state, Adam starts its averages from zero and the loss jumps.

**Save safely.** Write to a temporary file, then rename it with `os.replace`. If the machine dies in the middle of writing, the old file is still whole. Keep the last checkpoint and the best one.

**Loading can run code.** The classic format is based on Python's `pickle`, and a manipulated file can execute commands when it is opened. Recent versions of `torch.load` use `weights_only=True` by default, which limits this. Write it out anyway, and never load files from strangers with it switched off. The `safetensors` format stores only numbers, and it is common on Hugging Face for this reason.

**Loading on another machine.** A file saved on a GPU wants to go back to a GPU. `map_location="cpu"` prevents the error on your laptop.

## Technical example

Three small slips, measured: the "copy" that is not a copy, dropout left on during evaluation, and a restart without the optimizer state.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import copy
import torch
from torch import nn

torch.manual_seed(0)
X = torch.randn(300, 5)
y = (X[:, 0] * X[:, 1] + X[:, 2] > 0).long()

def make():
    torch.manual_seed(1)
    model = nn.Sequential(nn.Linear(5, 64), nn.ReLU(), nn.Dropout(0.4), nn.Linear(64, 2))
    return model, torch.optim.Adam(model.parameters(), lr=0.01)

def step(model, optimizer):
    model.train()
    loss = nn.functional.cross_entropy(model(X), y)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

@torch.no_grad()
def loss_now(model, evaluation=True):
    model.train(not evaluation)
    return nn.functional.cross_entropy(model(X), y).item()

model, optimizer = make()
for _ in range(50):
    step(model, optimizer)
at_50, alias, copied = loss_now(model), model.state_dict(), copy.deepcopy(model.state_dict())
for _ in range(200):
    step(model, optimizer)
for name, state in (("state_dict()", alias), ("deepcopy", copied)):
    other = make()[0]
    other.load_state_dict(state)
    print(f"weights of step 50 kept with {name:<13} loss {loss_now(other):.3f} (it was {at_50:.3f})")

print("evaluation mode, twice:", *(f"{loss_now(model):.3f}" for _ in range(2)))
print("dropout left on, twice:", *(f"{loss_now(model, evaluation=False):.3f}" for _ in range(2)))

saved_model, saved_optimizer = copy.deepcopy(model.state_dict()), copy.deepcopy(optimizer.state_dict())
def after_restart(with_optimizer):
    m, o = make()
    m.load_state_dict(saved_model)
    if with_optimizer:
        o.load_state_dict(saved_optimizer)
    torch.manual_seed(2)
    before = m[0].weight.clone()
    step(m, o)
    return (m[0].weight - before).abs().mean().item()
print(f"size of the first step after a restart: {after_restart(True):.4f} with optimizer state, {after_restart(False):.4f} without")
```

Running it prints:

```text
weights of step 50 kept with state_dict()  loss 0.053 (it was 0.142)
weights of step 50 kept with deepcopy      loss 0.142 (it was 0.142)
evaluation mode, twice: 0.053 0.053
dropout left on, twice: 0.076 0.093
size of the first step after a restart: 0.0019 with optimizer state, 0.0100 without
```

The "saved" weights of step 50 silently became the weights of step 250. In this example the later weights are better, so you would not even notice. When a model overfits, you would lose the best one. With dropout left on, the same model gets a worse score that changes on every call. And a restart without the optimizer state begins with a step that is several times too large.

## Real-life scenario

A researcher trains on cheap machines that can be stopped at any time. Her script saves the weights every hour, and it restarts eleven times in a weekend. The final score is clearly worse than a colleague's, with the same settings. What if she plots the loss over the whole weekend? There is a small jump at each restart: Adam had lost its averages, and the learning-rate schedule had started its warmup again. She adds the optimizer, the scheduler and the random states to the checkpoint, plus a test that compares "4 epochs" with "2 epochs, restart, 2 epochs". You write exactly that test in Exercise E04.

## Common mistakes

- `best = model.state_dict()` without a copy.
- Evaluating in training mode, or forgetting to switch back.
- Saving only the weights and calling it a checkpoint.
- Saving for the first time after ten hours, with a typing mistake in the path.
- Opening a downloaded file with `weights_only=False`.

## Check yourself

1. Write the five lines from memory. Where does clipping go?
2. Your validation accuracy changes when you evaluate the same model twice. What are the two most likely causes?
3. What if you save after every epoch into the same file, and the disk fills up in the middle?
4. A teammate sends you weights without anything else. What do you ask for before you can use them?
