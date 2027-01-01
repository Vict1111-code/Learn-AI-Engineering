---
id: c02
title: Derivatives, the chain rule and gradients
minutes: 50
---

## In plain words

Imagine walking on a hill in thick harmattan haze. You cannot see the valley, but your feet can feel which way the ground slopes and how steep it is. A derivative is that feeling: if I take a tiny step this way, how much higher or lower do I get? A gradient is the same feeling for every direction at once, one number for every knob you are allowed to turn. The one thing to remember: the gradient points uphill, so to make the error smaller you step the other way.

## Concept

A **derivative** tells you how fast an output changes when you nudge an input. If `f(x) = x²`, the derivative at `x = 3` is 6: increase `x` by a tiny amount `h` and `f` grows by about `6h`. In machine learning the output is the **loss** (how wrong the model is) and the inputs are the model's parameters. The **gradient** is the vector of derivatives with respect to every parameter. It points in the direction in which the loss increases fastest, so stepping the other way reduces it. That is how models learn.

## Deep dive

**Slope as a rate.** The derivative of `f` at `x` is the limit of `(f(x+h) - f(x)) / h` as `h` shrinks. You do not need to prove things, but you must be able to compute common ones: `x²` gives `2x`, `x³` gives `3x²`, a constant gives 0, `a·x + b` gives `a`.

**Partial derivatives and the gradient.** With several parameters, take the derivative with respect to one while holding the others fixed. Collect them in a vector: `∇f = (∂f/∂x₁, ∂f/∂x₂, ...)`. For `f(x, y) = x² + 3y` the gradient is `(2x, 3)`.

**The chain rule.** If `y = f(g(x))`, then `dy/dx = f'(g(x)) · g'(x)`: multiply the derivatives along the chain. If `g(x) = 3x + 1` and `f(u) = u²` then `y = (3x+1)²` and `dy/dx = 2(3x+1) · 3`. A neural network is a long chain of simple functions, and **backpropagation is nothing more than applying the chain rule systematically from the loss back to every parameter**. This is why the chain rule appears in the title of a whole video in the resource list.

**Numerical gradient.** You can estimate a derivative without algebra: `(f(x+ε) - f(x-ε)) / (2ε)` for a small `ε` such as `1e-5`. The *central* difference is much more accurate than the one-sided version. It is slow (two evaluations per parameter), so it is not used to train models, but it is the standard way to **check** a hand-derived gradient. A gradient check that fails means your backpropagation has a bug. Exercise E02 builds this tool.

**Loss surfaces.** Picture the loss as a landscape over the parameters. The gradient is the local uphill direction; flat places have zero gradient (minima, maxima or saddle points). Real loss surfaces have millions of dimensions, but the intuition of walking downhill carries over.

## Technical example

```python
import numpy as np

def f(x):                   # f(x) = sum(x^2) + 3*x[0]
    return float(np.sum(x**2) + 3 * x[0])

def grad_f(x):              # by hand: 2x everywhere, plus 3 on the first coordinate
    g = 2 * x
    g[0] += 3
    return g

def numeric_grad(f, x, eps=1e-5):
    g = np.zeros_like(x)
    for i in range(len(x)):
        xp, xm = x.copy(), x.copy()
        xp[i] += eps; xm[i] -= eps
        g[i] = (f(xp) - f(xm)) / (2 * eps)
    return g

x = np.array([1.0, -2.0])
print(grad_f(x), numeric_grad(f, x))   # nearly identical
```

## Real-life scenario

A bakery owner models profit as a function of price: raise the price and each sale earns more, but fewer people buy. She does not need a formula; she tries a price, measures profit, nudges the price up a little and measures again. If profit rose, she keeps nudging; if it fell, she backs off. That nudge-and-compare loop *is* a numerical derivative, and the habit of following the slope uphill is gradient ascent.

*What if she nudges by a huge amount, say doubling the price at once?* She jumps past the best price and might see profit crash, concluding wrongly that higher prices are always bad. Step size matters, which is the theme of the next concept and of learning rates in training.

## Common mistakes

- Forgetting the inner derivative in the chain rule.
- Using a one-sided numerical difference and a tolerance that is too tight.
- Choosing `ε` too small (rounding noise dominates) or too large (curvature dominates).
- Trusting a hand-derived gradient without checking it.

## Check yourself

1. What is the derivative of `(3x + 1)²`? Show the chain rule steps.
2. Why is the central difference more accurate than the forward difference?
3. What does it mean when the gradient is zero?
4. Why do we gradient-check but not train with numerical gradients?
