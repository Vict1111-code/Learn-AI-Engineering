---
id: c03
title: "Backpropagation: who is to blame, and by how much"
minutes: 75
---

## In plain words

A jollof rice stall gets a complaint: the rice was too salty. The owner does not fire everybody. She walks back through the kitchen: the cook added the salt, but the stock from the assistant was already salty, and the supplier's stock cubes were the strongest brand. Each person gets a share of the blame, in proportion to how much they changed the result. Backpropagation is that walk backward, done for every weight of the network at once. Each weight then moves a little in the direction that would have made the mistake smaller. The one thing to remember: the blame flows backward, one step at a time, and each step only needs to know about its neighbour.

## Concept

The network made a mistake. It has 200,000 weights. How much should each one change? **Backpropagation** answers that for all of them at once, by walking backward from the loss and asking at each step: "if this number had been slightly larger, how much would the loss have changed?" That sensitivity is the **gradient**. The method is the chain rule from Module 0.4, applied in a clever order, and it is what makes training large models affordable.

## Deep dive

**A chain of small steps.** Every calculation breaks into tiny operations: a sum, a product, a tanh. For each one you know the **local slope**. The rule for one step is always the same:

`gradient of the input = gradient of the output × local slope`

**Three patterns explain almost everything.**

- **Plus** copies the gradient to both inputs.
- **Times** swaps: each input receives the gradient times the *other* input's value.
- **A value used twice** receives the *sum* of both gradients.

**A small example by hand.** Let `loss = (w*x + b - y)**2` with `w=2, x=3, b=1, y=5`. Forward: `w*x = 6`, plus `b` is 7, minus `y` is 2, squared is 4. Backward: the square has slope `2*2 = 4`. The minus and the plus copy it, so `b` gets 4. The product swaps, so `w` gets `4*3 = 12`. Check: with `w = 2.01` the loss is `2.03**2 = 4.1209`. It rose by about 0.12, which is `12 × 0.01`.

**Why backward?** You could find each gradient by nudging one weight and running the network again. With 200,000 weights that is 200,000 runs *per step*. One backward pass gives all of them for roughly the cost of a few forward passes. This only works because there is a single loss at the end.

**With matrices.** For `Z = X @ W`, if `dZ` is the gradient at the output, then:

`dW = X.T @ dZ` and `dX = dZ @ W.T`

There is only one way to make the shapes fit, and a gradient *always* has the shape of its parameter. For an activation, multiply element by element by its slope. For a bias that was added to every row, sum over the rows.

**Memory is the price.** The backward pass needs values from the forward pass: `X` for `dW`, `H` for the slope of tanh. They must be kept. This is why training needs far more memory than prediction, and why a smaller batch fixes an "out of memory" error.

**Always check a gradient you wrote.** Compare with central differences, `(loss(w+h) - loss(w-h)) / (2h)` with `h` about `1e-5` in 64-bit numbers. A relative error below `1e-6` is good. Above `1e-3` is a bug, unless you are sitting on the corner of a ReLU. A wrong gradient does not crash. It only trains badly.

**What a gradient is not.** It is the direction for a *tiny* step from where you are now. It says nothing about the best weights, and nothing about cause. A large gradient can also just mean that the inputs are on a large scale.

## Technical example

Here is a two-layer network with a correct backward pass, and one with a realistic bug: the slope of tanh was forgotten.

```python
import numpy as np

rng = np.random.default_rng(0)
X, y = rng.normal(size=(200, 20)), rng.integers(0, 2, 200).astype(float)
W1, W2 = rng.normal(0, 0.3, (20, 30)), rng.normal(0, 0.3, (30, 1))

def forward(W1, W2):
    H = np.tanh(X @ W1)
    z = (H @ W2).ravel()
    return H, z, np.mean(np.maximum(z, 0) - z * y + np.log1p(np.exp(-np.abs(z))))

def backward(W1, W2, bug):
    H, z, _ = forward(W1, W2)
    dz = ((1 / (1 + np.exp(-z)) - y) / len(y))[:, None]   # (200, 1)
    dH = dz @ W2.T                                         # (200, 30)
    dZ1 = dH if bug else dH * (1 - H ** 2)
    return X.T @ dZ1, H.T @ dz                             # same shapes as W1 and W2

def worst_error(bug):
    g, worst = backward(W1, W2, bug)[0], 0
    for i, j in [(0, 0), (3, 7), (19, 29)]:
        up, down = W1.copy(), W1.copy()
        up[i, j] += 1e-5
        down[i, j] -= 1e-5
        num = (forward(up, W2)[2] - forward(down, W2)[2]) / 2e-5
        worst = max(worst, abs(num - g[i, j]) / (abs(num) + abs(g[i, j])))
    return worst

def train(bug, steps=300, lr=1.0):
    a, b = W1.copy(), W2.copy()
    for _ in range(steps):
        ga, gb = backward(a, b, bug)
        a -= lr * ga
        b -= lr * gb
    return forward(a, b)[2]

print("loss before training:", round(forward(W1, W2)[2], 3))
for bug in (False, True):
    verdict = "ok" if worst_error(bug) < 1e-6 else "WRONG GRADIENT"
    print("with the bug" if bug else "correct     ", "| check:", verdict, "| loss after 300 steps:", round(train(bug), 3))
```

Running it prints:

```text
loss before training: 0.888
correct      | check: ok | loss after 300 steps: 0.013
with the bug | check: WRONG GRADIENT | loss after 300 steps: 0.604
```

Look at the version with the bug. The loss goes *down*. If you only watched the curve, you would call it "learning slowly" and start changing the learning rate. The check compares three numbers and finds the truth at once. (The labels here are random, so the correct network is simply memorizing 200 rows. That is a useful test in itself: a network that cannot memorize a small batch has a bug.)

## Real-life scenario

A team writes a custom loss for a bank's fraud model, to make missed fraud cost more. The gradient has a sign mistake in one rarely used branch. What if nobody checks it? The model still improves, because most examples take the other branch. For six weeks the team tunes the network while large frauds are quietly pushed in the wrong direction. A new colleague adds a 15-line gradient check to the tests. It fails on the first run.

## Common mistakes

- Using `=` where gradients must be added with `+=`.
- Forgetting the slope of the activation.
- Dividing by the batch size in the loss but not in the gradient, or doing it twice.
- Summing a bias gradient over the wrong axis.
- Believing that a falling loss proves the gradient is right.

## Check yourself

1. For `loss = (a*b + a)**2` with `a=1, b=2`, find both gradients by hand. Where did you have to add?
2. `X` is `(32, 10)` and `W` is `(10, 4)`. What shape is `dZ`, and what shape is `X.T @ dZ`?
3. What if you had 1,000 separate losses and wanted the gradient of each one? Would backpropagation still be cheap?
4. Why does training need more memory than prediction?
