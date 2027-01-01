---
id: c04
title: "Autograd: letting the computer do the chain rule"
minutes: 75
---

## In plain words

A careful shop assistant writes every sale in a receipt book as it happens: this item, this price, this discount. At the end of the day, if the till is short, she can read the book backward and find exactly where the money went. Autograd keeps such a receipt book for your calculation. While the numbers move forward, it writes down every step. When you ask for the gradients, it reads the book backward and applies the rule for each step. The one thing to remember: autograd is not magic; it is a written record read backward.

## Concept

Writing a backward pass by hand teaches you a lot, once. For a network with a hundred kinds of layers it would be slow and full of mistakes. **Autograd** (automatic differentiation) does it for you. While your code runs forward, it writes down every operation. Then it reads that list backward and applies the rule for each step. PyTorch, JAX and TensorFlow are all built around this idea. In Exercise E04 you build it for single numbers, and after that `loss.backward()` is never magic again.

## Deep dive

**Record, then replay.** Each value remembers three things: its number, the values it came from, and a small function that passes the gradient back to them. Together they form a **graph** with no loops. Your ordinary Python code builds it, `if` and `for` included, and a new graph is made on every forward pass.

**The order matters.** A value may only pass its gradient on after it has received *all* of it. So you need an order in which every value comes after everything it was computed from, and then you walk it in reverse. This is a **topological order**.

**Add, never overwrite.** When a value is used in two places, both send a gradient and they must be added: `+=`. This is the most famous bug in home-made engines, because simple tests pass without it.

**Why PyTorch makes you zero the gradients.** The same `+=` means gradients also add up between training steps. If you forget `optimizer.zero_grad()`, step 10 uses the sum of ten gradients. It is a feature too: when a batch is too large for memory, you can run several small ones and let their gradients add up. This is called *gradient accumulation*, and you will use it for language models.

**The training loop is five lines.** Learn it once:

1. Forward: compute the prediction.
2. Loss: compare it with the target.
3. Zero the old gradients.
4. Backward: fill in the new ones.
5. Step: move each weight a little against its gradient.

**Leaves and results.** Weights are **leaves**: you created them, so they keep their gradient. Values in the middle are thrown away after the backward pass to save memory. In PyTorch, `x.grad` of a middle value is `None` unless you ask for it.

**Stop recording when you predict.** Recording costs memory and time. PyTorch has `torch.no_grad()` and `torch.inference_mode()` for this. A classic leak is `total += loss` in a training loop: it keeps the whole graph of every step alive. Use `loss.item()` to take only the number.

**It is exact, unlike nudging.** Autograd is neither symbolic algebra nor an approximation by small differences. It applies exact rules to actual numbers, so its only error is rounding.

**Real engines work on arrays.** Yours has one node per number, so a small network creates thousands of nodes. PyTorch has one node per matrix operation and runs each one in fast compiled code. The idea is the same.

**What it cannot do.** Rounding, `argmax` and counting have a slope of zero almost everywhere, so no signal passes through them. That is why you train on cross-entropy and only *report* accuracy.

## Technical example

This is a complete engine for `+` and `*`. It is short on purpose: yours in E04 has more operations and does not use recursion. The switch `overwrite` turns on the famous bug.

```python
class Num:
    overwrite = False

    def __init__(self, data, parts=()):
        self.data, self.grad, self.parts = data, 0.0, parts     # parts: (input, local slope)

    def __add__(self, o):
        return Num(self.data + o.data, ((self, 1.0), (o, 1.0)))

    def __mul__(self, o):
        return Num(self.data * o.data, ((self, o.data), (o, self.data)))

    def backward(self):
        order, seen = [], set()
        def visit(v):
            if id(v) not in seen:
                seen.add(id(v))
                for part, _ in v.parts:
                    visit(part)
                order.append(v)
        visit(self)
        self.grad = 1.0
        for v in reversed(order):
            for part, slope in v.parts:
                part.grad = v.grad * slope + (0.0 if Num.overwrite else part.grad)

for Num.overwrite in (False, True):
    a, b, c = Num(3.0), Num(4.0), Num(3.0)
    (a * b).backward()                  # each value used once
    (c * c + c).backward()              # c used three times: the answer is 2*3 + 1 = 7
    print("overwrites" if Num.overwrite else "adds up   ", "| d(ab)/da =", a.grad, "| d(cc + c)/dc =", c.grad)
Num.overwrite = False

def learn(zero_grad, steps=30, lr=0.1):
    w = Num(0.0)
    for _ in range(steps):
        error = w * Num(1.0) + Num(-5.0)         # the best w is 5
        loss = error * error
        if zero_grad:
            w.grad = 0.0
        loss.backward()
        w.data -= lr * w.grad
    return w.data

print("w with zeroed gradients:", round(learn(True), 2), "| without:", round(learn(False), 2))
```

Running it prints:

```text
adds up    | d(ab)/da = 4.0 | d(cc + c)/dc = 7.0
overwrites | d(ab)/da = 4.0 | d(cc + c)/dc = 3.0
w with zeroed gradients: 4.99 | without: 3.09
```

The first column is right in both versions, which is how this bug survives a careless test. The second shows it. In the last line, the only difference is one forgotten reset: the first run settles close to 5, while the second swings back and forth around it and ends far away.

## Real-life scenario

A startup trains a model to read handwritten delivery addresses. Memory use grows slowly, and after three hours the job crashes. They rent a larger machine, and it crashes after six hours. What if they rent an even bigger one? It crashes after twelve. The log line contains `running_loss += loss`. Every step's graph is kept alive because the total still points to it. With `loss.item()` the memory stays flat, on the original machine. Someone who has built an engine sees this in a minute, because they know what a result carries with it.

## Common mistakes

- Overwriting gradients instead of adding them.
- Forgetting to zero gradients before each step.
- Keeping `loss` instead of `loss.item()` in a running total.
- Recording a graph during prediction.
- Trying to train directly on accuracy.

## Check yourself

1. In which order would you visit the values for `d = a*b; e = d + a; f = e*d`? Why must `d` wait?
2. Your gradient is exactly twice what you expect. Name two possible causes.
3. What if you call `backward()` on three small batches before one step? What should you do to the losses so that the result equals one large batch?
4. Why does PyTorch need no special code for an `if` in your forward pass?
