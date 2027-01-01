# Worked examples: Neural networks and backpropagation

All data is synthetic with fixed seeds. The numbers come from the lesson snippets and from my own run of the project.

## Example 1. Sixteen neurons that equal one

On the "same sign" problem, a network without an activation scores 0.520 with 1, 2, 4 or 16 neurons. With ReLU it scores 0.682, 0.775, 0.980 and 0.998.

**Scenario.** A colleague's network is no better than your logistic regression. *What if you add more layers?* If the activation is missing, nothing changes. Look for the bend before you look for more size.

## Example 2. A free test before training

An untrained classifier should have a loss near `log(k)`:

```python
import math

for k in (2, 10, 1000, 50000):
    print(f"{k:>6} classes: {math.log(k):.2f}")
```

It prints:

```text
     2 classes: 0.69
    10 classes: 2.30
  1000 classes: 6.91
 50000 classes: 10.82
```

**Scenario.** You start training a language model with 50,000 possible tokens and the first loss is 31. *What does this tell you before you spend any money?* The model is confidently wrong before it has seen anything. The last layer starts far too large. Stop and fix it now.

## Example 3. The signal that never arrived

Through ten sigmoid layers the signal shrank from 0.18 to 0.0000004. With tanh it was 0.21 at the first layer.

**Scenario.** The last layers of a deep network learn and the first ones stay random. *What if you raise the learning rate to help the first layers?* The last layers explode long before the first ones move. Change the activation or the starting weights instead.

## Example 4. The loss falls, and the gradient is wrong

With the slope of tanh forgotten, the loss fell from 0.888 to 0.604. With the correct gradient it reached 0.013.

**Scenario.** You wrote a new layer, and training "works, but slowly". *What should you do first?* Not tune. Compare a few gradients with central differences. It takes ten minutes.

## Example 5. One forgotten line

In a problem where the best weight is 5, thirty steps with zeroed gradients ended at 4.99. Without zeroing they ended at 3.09, still swinging.

**Scenario.** The loss goes down, up, down and up again. *What are your suspects?* A learning rate that is too high, or gradients that are not zeroed. Print the gradient of one weight for a few steps. If it keeps growing while the loss does not, it is the second.

## Example 6. How good is "good" for a small network?

On the two-moons data of the project, a model with no hidden layer reaches 0.885 on the test points. One hidden layer of 8 tanh neurons reached 0.913 to 0.924 in 300 steps, and two layers of 8 reached 0.974 to 0.975.

**Scenario.** You report "97% accuracy" to your manager. *What if she asks what a simple model gives?* 88.5%. The network adds nine points, and now the number means something.

## Example 7. One neuron, weighed by hand

A solar-kit shop scores a pay-as-you-go customer with one neuron: three inputs, three weights and a bias. Print every part of the sum before the activation.

```python
import math

inputs = {"months paid": 6, "missed payments": 2, "kit size (kW)": 1.5}
weights = {"months paid": 0.4, "missed payments": -1.1, "kit size (kW)": 0.3}
bias = -0.5

total = bias
for name, x in inputs.items():
    part = x * weights[name]
    total += part
    print(f"{name:<16} {x:>4} x {weights[name]:+.1f} = {part:+.2f}")
print(f"{'bias':<16} {bias:+.2f}")
print(f"sum z = {total:+.2f}")
print(f"sigmoid(z) = {1 / (1 + math.exp(-total)):.3f}   (chance of finishing the plan)")
print(f"identity(z) = {total:+.2f}   (the same neuron for a number)")
```

It prints:

```text
months paid         6 x +0.4 = +2.40
missed payments     2 x -1.1 = -2.20
kit size (kW)     1.5 x +0.3 = +0.45
bias             -0.50
sum z = +0.15
sigmoid(z) = 0.537   (chance of finishing the plan)
identity(z) = +0.15   (the same neuron for a number)
```

**Scenario.** The weighted sum is only 0.15, so the sigmoid says 0.537: the neuron is barely more sure than a coin. Two missed payments almost cancel six good months. Printing the parts shows *why*, which no single probability can do. *What if* the same neuron must predict next month's kWh instead? Keep the sum and drop the squashing: the identity gives 0.15 itself. The only difference between a yes/no neuron and a number neuron is the last step (exercise E05).

## Example 8. The gradient check that catches a forgotten slope

A tanh layer with fixed output weights. Compare two hand-written gradients with central differences: one correct, one that forgot the `1 - H**2` of tanh.

```python
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(size=(8, 3))
W = rng.normal(size=(3, 4)) * 0.5
v = rng.normal(size=4)               # fixed weights of the output: loss = sum(tanh(X @ W) @ v)


def loss(W):
    return float(np.sum(np.tanh(X @ W) @ v))


def grad_right(W):
    H = np.tanh(X @ W)
    return X.T @ (np.ones((8, 1)) * v * (1 - H**2))


def grad_forgot_slope(W):
    return X.T @ (np.ones((8, 1)) * v)          # the 1 - H**2 is missing


def numeric(W, h=1e-5):
    G = np.zeros_like(W)
    for idx in np.ndindex(W.shape):
        old = W[idx]
        W[idx] = old + h
        up = loss(W)
        W[idx] = old - h
        down = loss(W)
        W[idx] = old
        G[idx] = (up - down) / (2 * h)
    return G


def rel_error(a, b):
    return float(np.max(np.abs(a - b) / np.maximum(np.abs(a) + np.abs(b), 1e-8)))


N = numeric(W)
err = rel_error(grad_right(W), N)      # the last digits depend on the computer, so we only say how small it is
print("correct gradient:  largest relative error", "below 1e-9" if err < 1e-9 else f"{err:.1e}")
print(f"slope forgotten:   largest relative error {rel_error(grad_forgot_slope(W), N):.1e}")
```

It prints:

```text
correct gradient:  largest relative error below 1e-9
slope forgotten:   largest relative error 1.0e+00
```

**Scenario.** The correct gradient agrees with the numeric one to at least nine digits. The broken one has a relative error of 1.0, which means "nothing alike". Nothing crashed in either case, and the broken one would still train a little, as example 4 showed. *What if* the relative error were 1e-4? For float64 that is suspicious: look for a small mistake, such as a missing term at a ReLU kink or a wrong sign on one bias. Below 1e-7 you can trust the gradient.

## Example 9. Four points that no straight line can split

XOR: the answer is 1 when exactly one input is 1. A network with 4 tanh neurons and one sigmoid output, trained with the backward pass from lesson 3, written out in six lines.

```python
import numpy as np

X = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
y = np.array([0.0, 1.0, 1.0, 0.0])                 # XOR: no straight line separates it
rng = np.random.default_rng(3)
W1, b1 = rng.normal(0, 1, (2, 4)), np.zeros(4)
w2, b2 = rng.normal(0, 1, 4), 0.0

for step in range(2001):
    H = np.tanh(X @ W1 + b1)                        # forward
    p = 1 / (1 + np.exp(-(H @ w2 + b2)))
    loss = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
    if step % 500 == 0:
        print(f"step {step:>4}: loss {loss:.3f}, predictions {np.round(p, 2).tolist()}")
    dz = (p - y) / 4                                # backward
    dH = np.outer(dz, w2) * (1 - H**2)
    w2, b2 = w2 - 1.0 * H.T @ dz, b2 - 1.0 * dz.sum()
    W1, b1 = W1 - 1.0 * X.T @ dH, b1 - 1.0 * dH.sum(axis=0)
```

It prints:

```text
step    0: loss 1.385, predictions [0.5, 0.38, 0.02, 0.02]
step  500: loss 0.005, predictions [0.0, 1.0, 0.99, 0.01]
step 1000: loss 0.002, predictions [0.0, 1.0, 1.0, 0.0]
step 1500: loss 0.002, predictions [0.0, 1.0, 1.0, 0.0]
step 2000: loss 0.001, predictions [0.0, 1.0, 1.0, 0.0]
```

**Scenario.** The untrained network is wrong on three of four points. After 500 steps every prediction is on the right side of 0.5, and the loss keeps shrinking towards 0. Logistic regression can never do this, because the two classes sit on opposite corners. *What if* you delete the `np.tanh`? The network becomes a straight line again, and the loss stops near `log(2) = 0.693`, with every prediction close to 0.5. This is example 1 in four points.
