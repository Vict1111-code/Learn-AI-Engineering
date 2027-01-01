---
id: c02
title: "Activations and losses: keeping the signal alive"
minutes: 60
---

## In plain words

Think of a school where the head teacher sends a correction back down a long line of class teachers. If every teacher passes on only half of the message, the first teacher hears almost nothing. The activation decides how much of the message each teacher passes back. The loss is the report card at the end of the line: one number that says how wrong the whole school was. If the report card is written carelessly, it can show a blank instead of a grade, and then nobody learns anything. The one thing to remember: choose a bend that passes the message back, and a loss that can never turn into a blank.

## Concept

Two choices decide whether a network can learn at all. The **activation** decides how much of the learning signal survives the trip back through the layers. The **loss** turns "how wrong are we?" into one number, and its slope is where that signal starts. Bad choices do not crash. They give a model that learns nothing in its first layers, or a loss that suddenly reads `nan`.

## Deep dive

**The slope is what counts.** During learning, the signal is multiplied by the slope of the activation at every layer.

| Activation | Output | Slope | Use it for |
|---|---|---|---|
| Sigmoid | 0 to 1 | at most 0.25, near 0 at the ends | The output of a yes/no model, and gates |
| Tanh | -1 to 1 | at most 1, near 0 at the ends | Small networks and older sequence models |
| ReLU | 0 and up | 1 or 0 | The default for hidden layers |
| GELU, SiLU | a smooth ReLU | between about -0.1 and 1.1 | Transformers |

**Vanishing gradients.** Ten sigmoid layers multiply the signal by at most 0.25 ten times, which is less than one millionth. The first layers hardly move. This is why deep sigmoid networks were so hard to train, and one reason ReLU changed the field.

**Dead neurons.** ReLU has its own problem. If a neuron's sum is negative for *every* example, its slope is always 0, so it never gets a signal and never recovers. A learning rate that is too high often causes this. Check the share of neurons that are zero for a whole batch. A few are normal. Half is an alarm. "Leaky" ReLU keeps a small slope on the negative side.

**The scale of the starting weights.** Each layer multiplies the signal by its weights. If they are too small, the signal fades. If too large, it explodes. For a layer with `n` inputs, a standard deviation of `sqrt(2/n)` suits ReLU and `sqrt(1/n)` suits tanh. PyTorch starts layers for you, but you should be able to check it.

**The output layer and the loss belong together.**

| Task | Last layer | Loss | Loss when guessing |
|---|---|---|---|
| A number | nothing | mean squared error | the variance of `y` |
| Yes or no | one logit, sigmoid | binary cross-entropy | `log(2)`, about 0.693 |
| One of `k` classes | `k` logits, softmax | cross-entropy | `log(k)` |

The last column is a free test. Before training, a classifier with 10 classes should have a loss near `log(10)`, about 2.30. If it starts at 9, the initial weights are too large or the labels do not match the outputs.

**Why cross-entropy and not squared error for classes?** With a sigmoid and squared error, a model that is completely wrong and very sure sits on the flat end of the curve, so it gets almost no signal. With cross-entropy the flat part cancels out. The signal at the logit is simply `p - y`: the more wrong, the stronger. You used this in Module 1.2.

**Work with logits, not probabilities.** Computers round very small probabilities to 0, and `log(0)` is minus infinity. The stable versions take logits and never form the probability. That is why PyTorch has `BCEWithLogitsLoss`, and why its `CrossEntropyLoss` expects raw logits. Putting a softmax in front of `CrossEntropyLoss` is a very common silent bug: it runs, and it learns slowly. You write the stable versions in Exercise E02.

## Technical example

This sends a signal backward through ten layers of 64 neurons and compares its average size at the last and the first layer.

```python
import numpy as np

def signal(name, depth=10, n=64):
    rng = np.random.default_rng(0)
    a = rng.normal(size=(500, n))
    layers = []
    for _ in range(depth):
        W = rng.normal(0, np.sqrt((2 if name == "relu" else 1) / n), (n, n))
        z = a @ W
        if name == "sigmoid":
            a = 1 / (1 + np.exp(-z))
            slope = a * (1 - a)
        elif name == "tanh":
            a = np.tanh(z)
            slope = 1 - a ** 2
        else:
            a = np.maximum(z, 0)
            slope = (z > 0) * 1.0
        layers.append((W, slope))
    g, sizes = np.ones_like(a), []
    for W, slope in reversed(layers):
        g = (g * slope) @ W.T
        sizes.append(np.abs(g).mean())
    return sizes[0], sizes[-1]

for name in ("sigmoid", "tanh", "relu"):
    last, first = signal(name)
    print(f"{name:<8} last layer {last:.2f}   first layer {first:.7f}")

p, z = 1 / (1 + np.exp(-40.0)), 40.0      # very sure of "yes", but the label is 0
print("1 - p is", 1 - p, " stable loss is", max(z, 0) - z * 0 + np.log1p(np.exp(-abs(z))))
```

Running it prints:

```text
sigmoid  last layer 0.18   first layer 0.0000004
tanh     last layer 0.72   first layer 0.2128420
relu     last layer 0.96   first layer 1.7955809
1 - p is 0.0  stable loss is 40.0
```

With sigmoid, the first layer receives a signal hundreds of thousands of times smaller than the last. Tanh and ReLU keep it alive. The final line shows the other danger: `1 - p` was rounded to exactly 0, so `log(1 - p)` would be minus infinity, while the stable form gives the correct loss of 40.

## Real-life scenario

A clinic's software company trains a network to sort scanned forms into 12 types. The loss starts at 2.48, falls to 2.1 and stays there. The team doubles the data. What if someone had first compared the start with `log(12)`, which is 2.48? That part was healthy. So the problem was in the signal, not in the start. They find a softmax inside the model *and* another one inside the loss function. The double softmax squeezes all scores together, so the model can never become confident and its loss can never get close to zero. They remove one line and cancel the order for new data.

## Common mistakes

- Sigmoid in the hidden layers of a deep network.
- A softmax before a loss that already contains one.
- Computing `log(p)` from a rounded probability.
- Not looking at the very first loss value.
- Squared error for classification.

## Check yourself

1. You have 50 classes. What should the loss be before training, and what would a value of 15 tell you?
2. Why can a ReLU neuron die, and what would you print to find out?
3. What if you clip probabilities to at least `1e-7` instead of using logits? What happens to the gradient of a very wrong prediction?
4. A regression model has a sigmoid on its last layer. Which targets can it never reach?
