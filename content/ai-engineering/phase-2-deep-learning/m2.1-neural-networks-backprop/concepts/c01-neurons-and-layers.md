---
id: c01
title: "Neurons and layers: why the bend matters"
minutes: 60
---

## In plain words

A market trader decides whether to restock tomatoes by weighing a few signs: how many crates are left, whether it is Friday, whether rain is coming. Each sign counts for a little or a lot, and when the total passes a certain point, the answer is yes. One neuron is exactly that small habit of weighing signs. A network is many such traders in rows, where the second row listens to the first row instead of looking at the market. The bend in each answer, the "yes only past a point", is what lets the rows build ideas that no single trader has. The one thing to remember: without the bend, a whole crowd of neurons is no smarter than one.

## Concept

You already know a neural network with no hidden layer: it is the logistic regression from Module 1.2. A **neuron** does what that model does. It multiplies each input by a weight, adds the results and a bias, and passes the sum through a simple function called an **activation**. A **layer** is many neurons looking at the same inputs. A **network** is layers in a row, where each layer reads the output of the one before.

The new power comes from that small activation function. Without it, stacking layers gives you nothing. With it, the network can build its own features, the job you did by hand in Module 1.6.

## Deep dive

**One layer is one matrix product.** With examples as rows, `H = activation(X @ W + b)`. If `X` is `(n, d)` and the layer has `h` neurons, then `W` is `(d, h)`, `b` is `(h,)` and `H` is `(n, h)`. Each *column* of `W` is one neuron. Write the shapes next to the code and most bugs disappear.

**Why the activation is needed.** Two layers without one compute `(X @ W1) @ W2`. That equals `X @ (W1 @ W2)`, and `W1 @ W2` is just another matrix. A hundred layers collapse into one straight-line model. The bend between the layers stops the collapse.

**What a ReLU neuron does.** `relu(z) = max(z, 0)` is zero on one side of a line and rises on the other. One neuron makes one fold in the plane. Adding several folds with different weights builds corners, valleys and islands. A classifier's boundary is where this folded surface crosses zero.

**Width and depth.** More neurons in a layer mean more folds. More layers let later neurons combine earlier folds, which often describes complicated shapes with fewer weights. In theory one wide enough layer can approximate any continuous function on a limited region. That theorem promises such weights *exist*. It does not say training will find them, nor how many you need.

**Counting parameters.** A layer from `d` to `h` has `d*h + h` numbers. A network `[784, 256, 10]` has `784*256 + 256 + 256*10 + 10 = 203,530`. At 4 bytes each that is about 0.8 MB. You will do this same sum for language models with billions of weights.

**Weights must start random.** If all neurons in a layer start equal, they receive equal gradients and stay equal forever. You would pay for 256 neurons and get one. Biases may start at zero. How *large* the random weights should be is a topic for the next lesson and for Module 2.2.

**A network is not a brain.** The word "neuron" is history. In practice, think of matrix products with bends between them.

**When not to use one.** On tables with a few thousand rows, the boosted trees of Module 1.3 are usually faster to train and hard to beat. Networks earn their cost on images, sound, text, and other data where good features are difficult to write by hand.

## Technical example

The label is 1 when both inputs have the same sign. No straight line separates these points. The same training code runs with and without the activation.

```python
import numpy as np

rng = np.random.default_rng(0)
X = rng.uniform(-1, 1, (400, 2))
y = (X[:, 0] * X[:, 1] > 0).astype(float)

def fit(hidden, use_relu, steps=3000, lr=0.5):
    r = np.random.default_rng(1)
    W1, b1 = r.normal(0, 1, (2, hidden)), np.zeros(hidden)
    W2, b2 = r.normal(0, 1, (hidden, 1)), np.zeros(1)
    for _ in range(steps):
        Z = X @ W1 + b1                              # (400, hidden)
        H = np.maximum(Z, 0) if use_relu else Z
        p = 1 / (1 + np.exp(-(H @ W2 + b2)))         # (400, 1)
        d = (p - y[:, None]) / len(X)                # the backward pass, explained in lesson 3
        d1 = (d @ W2.T) * ((Z > 0) if use_relu else 1)
        W2 -= lr * H.T @ d
        b2 -= lr * d.sum(axis=0)
        W1 -= lr * X.T @ d1
        b1 -= lr * d1.sum(axis=0)
    return ((p[:, 0] > 0.5) == y).mean()

print("neurons   no activation    relu")
for hidden in (1, 2, 4, 16):
    print(f"{hidden:>7}   {fit(hidden, False):>13.3f}   {fit(hidden, True):.3f}")
```

Running it prints:

```text
neurons   no activation    relu
      1           0.520   0.682
      2           0.520   0.775
      4           0.520   0.980
     16           0.520   0.998
```

Without the activation, 16 neurons are exactly as good as one: close to guessing. With it, each extra neuron adds a fold, and four are nearly enough. These are training scores, which is fair here because the question is what the model *can* draw, not how well it generalizes.

## Real-life scenario

A farm sensor company predicts pump failure from temperature and vibration. Failures happen when *one* of them is high and the other is low, because then the pump is running dry or blocked. A logistic regression finds nothing. An engineer tries a "deep" network with five layers and gets the same poor result. What if nobody looks at the code? The team concludes that the sensors are useless and removes them. The network had been built without activations, so it was the same logistic regression with 50 times more weights. One added line fixes it. So would one multiplied feature, `temperature * vibration`, which is the cheaper answer when you already know the pattern.

## Common mistakes

- Forgetting the activation between layers. There is no error, only a weak model.
- Putting ReLU on the *last* layer. The output can then never be negative.
- Starting all weights at zero.
- Not scaling the inputs. A column in the thousands drowns the others, as in Module 1.2.
- Reaching for a network on a small table before trying a baseline.

## Check yourself

1. A layer takes 20 inputs and has 50 neurons. What are the shapes of `W`, `b` and the output for 32 rows? How many parameters is that?
2. Why does a network with ten layers and no activation behave like one layer?
3. What if two hidden neurons start with exactly the same weights?
4. What shape does a single ReLU neuron draw over a two-dimensional plane?
