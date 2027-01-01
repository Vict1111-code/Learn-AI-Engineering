---
id: c03
title: The training run
minutes: 70
---

## In plain words

A pilot does not take off and then look for the problem. Before every flight there is a short checklist, in a fixed order, and each check takes a minute. A training run is the same: check the first loss, check that the model can learn one small batch by heart, check the learning rate, and only then start the long run. During the flight, the pilot speeds up gently at the start and slows down gently at the end, and so does the learning rate. Remember this: cheap checks before the run save expensive hours later.

## Concept

A long training run is like a long flight. Almost all of the work happens before the start. You check the instruments in a fixed order, and each check is cheap. Only then do you take off. Whoever skips the checks finds the mistake after three hours, and does not know which of ten things it was.

## Deep dive

**The order of the checks:**

1. **Shapes and mask.** Changing a later token changes no earlier output. Seconds.
2. **The first loss** is near `log(vocab)`. One second.
3. **Learn one batch by heart.** The loss must go to almost 0. A minute. If not, there is a bug, and more data will not help.
4. **An invented language** with a known best loss, as in E04. A minute.
5. **300 real steps**, with two or three learning rates.
6. **The long run**, with logs, and with checkpoints that you can continue from.

**The learning rate has a shape.** First it rises for about 100 steps, the *warm-up*, since the first gradients point anywhere. Then it falls along half a cosine wave to a tenth. The big steps come first and the fine ones at the end.

**Which value?** I tested three, with 300 steps each. All else was equal:

| Highest learning rate | Validation loss after 300 steps |
|---|---|
| 0.0002 | 5.52 |
| **0.002** | **4.50** |
| 0.02 | 4.88 |

The factor between them is 10. Always search in such large steps first. The difference between 0.002 and 0.003 is small. The difference between 0.0002 and 0.002 is an hour of your life. And be careful: the largest value did not explode, because the gradient was clipped. It was only worse, and nothing in the curve looked broken.

**Weight decay** pulls weights to zero. Use it for the matrices, and leave out the scales of the normalization layers.

**Clipping** limits the length of the gradient, usually to 1. It protects you from single bad batches.

**Accumulation.** Is a large batch too much for the memory? Calculate the gradient of 8 small batches, add them up, and make one step. The result is the same as with one large batch, *if* you divide by 8. The example shows what happens if you forget it.

**Read the run.** This is mine, 2,000 steps with 32 windows of 128 tokens:

| Step | Training loss (one batch) | Validation loss |
|---|---|---|
| 0 | 8.35 | |
| 250 | 4.93 | 4.58 |
| 500 | 4.28 | 4.16 |
| 1,000 | 3.97 | 3.84 |
| 1,500 | 3.64 | 3.67 |
| 2,000 | 3.53 | 3.58 |

More than half of the total progress came in the first 100 steps. The gap between the two columns is small, so the model is not overfitting. It has read 8.2 million tokens, that is the whole text 2.7 times. The curve still falls at the end. A longer training or a larger model would help. How much, and which of the two? That is the question of Module 3.4.

**Save enough.** For continuing you need the weights, the state of the optimizer, the step, the state of the random generators, and the settings. With the weights alone, you can write text, but not continue as if nothing had happened.

## Technical example

Eight small batches instead of one large one, with and without the division.

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch

torch.manual_seed(0)
x, true = torch.randn(64, 5), torch.tensor([1.0, -2.0, 0.5, 3.0, 0.0])
y = x @ true

def gradient(parts, divide):
    w = torch.zeros(5, requires_grad=True)
    for a, b in zip(x.chunk(parts), y.chunk(parts)):
        loss = ((a @ w - b) ** 2).mean()
        (loss / parts if divide else loss).backward()
    return w.grad

whole = gradient(1, True)
for name, g in (("8 parts, divided", gradient(8, True)), ("8 parts, not divided", gradient(8, False))):
    clipped = lambda v: v * min(1.0, 1.0 / v.norm().item())
    print(f"{name:<21} length {g.norm() / whole.norm():.2f} times the right one,"
          f" after clipping {clipped(g).norm() / clipped(whole).norm():.2f} times")
```

Running it prints:

```text
8 parts, divided      length 1.00 times the right one, after clipping 1.00 times
8 parts, not divided  length 8.00 times the right one, after clipping 1.00 times
```

Without the division, the gradient is eight times too long. With clipping, both look the same here, because both are longer than the limit. So the bug is invisible at the start. Later, when the gradients become smaller, the steps are far too large. That is why E03 tests this *without* clipping.

## Real-life scenario

A small team rents a GPU for a weekend. On Saturday morning they start the long run, without checks, to lose no time. On Sunday evening the model writes the same word again and again. The cause: `y` was not moved, so the model had learned to repeat its input. The loss had been 0.02 since Saturday noon, and everybody was happy about it. What if they had asked on Saturday whether 0.02 is *possible*? A counting model has 3.9, and a loss close to zero on new text is never a success. They learned to write down, before the start, which value they expect.

## Common mistakes

- Starting with the long run.
- Searching the learning rate in small steps.
- Judging by the training loss of single batches. It jumps.
- Gradients that are not reset, or not divided.
- Saving only the weights.
- Being happy about a loss that is too good.

## Check yourself

1. How many tokens does the model see in 2,000 steps with 32 windows of 128?
2. What does it mean if step 3 of the checks works and step 4 does not?
3. The training loss falls and the validation loss rises. What do you do, and what if you have no more text?
4. What if you continue a run without the state of the optimizer? What will you see in the curve?
