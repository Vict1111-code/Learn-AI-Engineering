---
id: c02
title: "Adam and AdamW: a step size for every weight"
minutes: 60
---

## In plain words

A tailor makes one suit for a tall customer and another for a short one. Giving everybody the same size would fit nobody well. Adam is a tailor for weights: it watches how big each weight's pushes usually are, and gives each weight a step that fits. Weights that are pushed hard all the time get calmer steps, and weights that are rarely pushed get bolder ones. AdamW adds a small, steady pull that keeps every weight from growing too large, and keeps that pull separate from the fitting. The one thing to remember: Adam gives every weight its own step size, and AdamW keeps the shrinking separate.

## Concept

SGD uses one learning rate for every weight. But some weights get large gradients all the time, and others get tiny ones. **Adam** gives each weight its own step size. It keeps two running averages: the gradient (which way?) and the squared gradient (how large, usually?). It divides the first by the square root of the second. Every weight then moves by roughly the learning rate, whatever the size of its gradient. **AdamW** is Adam with a corrected way of keeping weights small, and it is the usual starting point for transformers.

## Deep dive

**The recipe.** For each weight, with `g` as its gradient:

1. `m = 0.9*m + 0.1*g`, the average direction. This is momentum in another form.
2. `s = 0.999*s + 0.001*g**2`, the average squared size.
3. Correct both, because they started at zero: `m / (1 - 0.9**t)` and `s / (1 - 0.999**t)`.
4. Move by `lr * m / (sqrt(s) + eps)`.

**What the division means.** Multiply all gradients by 1,000 and nothing changes: `m` and `sqrt(s)` both grow by 1,000. So Adam does not care about the scale of the loss or of the inputs nearly as much as SGD does. If the gradient of a weight always points the same way, the step is close to `lr`. If it is mostly noise, `m` averages to almost nothing and the step is small.

**Why the correction in step 3?** At the first step `m` contains only a tenth of the gradient, and `sqrt(s)` only about 3% of it. Without the correction the first step would be about three times too large.

**Typical learning rates are different.** 0.001 is a common first try for Adam, while SGD often wants 0.01 to 1. Never compare two optimizers at the *same* learning rate. The number does not mean the same thing.

**Weight decay.** Large weights often mean overfitting, so we pull all weights a little toward zero, as ridge did in Module 1.2. For plain SGD you can do this by adding `decay * w` to the gradient. In Adam that breaks: the added part is *divided by the size of the gradient* like everything else. Weights with large gradients are then hardly decayed at all. AdamW takes the decay out of the gradient and applies it directly: `w = w - lr * decay * w`. All weights shrink by the same share.

**What not to decay.** Biases and the scale numbers of normalization layers are usually left out. They do not cause overfitting, and pulling them to zero can hurt.

**Is Adam better than SGD?** Not in general. Adam forgives a poor choice of settings and handles badly scaled problems. It is the common choice for language models. For image networks, well-tuned SGD with momentum is often equal or better. In this module's project, all of them end within one percentage point once each has been *tuned*. If a paper or a blog says that a new optimizer wins, check whether the old one was tuned with the same effort.

**The cost.** Adam stores two extra numbers per weight. A model with 1 billion weights in 32-bit needs 4 GB for the weights and another 8 GB for Adam. Remember this in Module 2.7.

## Technical example

First, three inputs with very different scales. Then the decay problem: two weights whose gradients only swing back and forth, one by 10 and one by 0.1, so that only the decay should move them.

```python
import numpy as np

def adam(grad, w, lr, steps, l2=0.0, decoupled=0.0):
    m, s = np.zeros_like(w), np.zeros_like(w)
    for t in range(1, steps + 1):
        g = grad(w, t) + l2 * w
        m, s = 0.9 * m + 0.1 * g, 0.999 * s + 0.001 * g ** 2
        w = w - lr * decoupled * w
        w = w - lr * (m / (1 - 0.9 ** t)) / (np.sqrt(s / (1 - 0.999 ** t)) + 1e-8)
    return w

rng = np.random.default_rng(0)
scale = np.array([1.0, 0.1, 0.01])
X = rng.normal(size=(500, 3)) * scale
y = X @ (np.array([2.0, -1.0, 0.5]) / scale)          # each input matters: 2, -1 and 0.5 after scaling

def gradient(w, t):
    return 2 * X.T @ (X @ w - y) / len(y)

w = np.zeros(3)
for _ in range(500):
    w = w - 0.4 * gradient(w, 0)
print("correct  [ 2.   -1.    0.5 ]")
print("SGD     ", np.round(w * scale, 2))
print("Adam    ", np.round(adam(gradient, np.zeros(3), 0.4, 500) * scale, 2))

def swinging(w, t):
    return np.array([10.0, 0.1]) * (-1) ** t           # no useful direction at all

for name, kw in (("L2 in the gradient", {"l2": 0.1}), ("AdamW", {"decoupled": 0.1})):
    print(f"{name:<19} weights after 1000 steps, from 1.0:", np.round(adam(swinging, np.ones(2), 0.01, 1000, **kw), 2))
```

Running it prints:

```text
correct  [ 2.   -1.    0.5 ]
SGD      [ 1.99 -0.97  0.02]
Adam     [ 2.  -1.   0.5]
L2 in the gradient  weights after 1000 steps, from 1.0: [ 0.92 -0.  ]
AdamW               weights after 1000 steps, from 1.0: [0.37 0.37]
```

SGD learned the first two inputs and almost ignored the third, whose gradient is tiny. Adam found all three. In the second part, the same decay setting should treat both weights alike. With L2 inside Adam it hardly touched the weight with large gradients and wiped out the other one. AdamW shrank both by the same share.

## Real-life scenario

A company trains a price model on columns such as "distance in metres" and "is weekend". With SGD, the weekend column seems useless and an analyst removes it from the product. What if nobody checks why? The column mattered: its gradient was thousands of times smaller, so its weight had barely moved when training stopped. Scaling the inputs is the proper repair. Adam would also have hidden the problem. Knowing *which* of the two you are relying on is the point.

## Common mistakes

- Comparing optimizers at one shared learning rate.
- Using Adam with L2 and calling it AdamW. In PyTorch, `Adam(weight_decay=...)` and `AdamW(weight_decay=...)` are different by default.
- Skipping input scaling "because Adam handles it".
- Saving the weights but not the optimizer state, then wondering why the loss jumps after a restart.
- Decaying biases and normalization parameters without thinking.

## Check yourself

1. You multiply the loss by 100. What happens to the steps of SGD, and to those of Adam?
2. Why is the very first Adam step about the size of the learning rate?
3. What if a weight receives a gradient only once every 1,000 steps? How large is its step at that moment, compared with SGD?
4. A colleague shows that optimizer A beats B, both at a learning rate of 0.001. What do you ask for?
