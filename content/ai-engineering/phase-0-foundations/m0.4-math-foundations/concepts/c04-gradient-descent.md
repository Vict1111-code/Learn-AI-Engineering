---
id: c04
title: Gradient descent and fitting a line
minutes: 50
---

## In plain words

Gradient descent is walking down that hazy hill one step at a time: feel the slope, step downhill, feel again. The learning rate is the length of your stride. Tiny strides get you down, but slowly. Huge strides jump over the valley and up the other side, and each jump can land you higher than before. The one thing to remember: watch the error every few steps; it should keep going down, and if it goes up, shorten your stride.

## Concept

**Gradient descent** is the algorithm that trains almost every modern model. Start with guessed parameters, measure the loss, compute the gradient, take a small step in the opposite direction, and repeat. The size of the step is the **learning rate**. Fitting a straight line to data is the smallest honest example, and everything in Phase 2 is the same loop with more parameters.

## Deep dive

**The model and the loss.** We believe `cost ≈ w · distance + b`. For each data point the error is `prediction - actual`. The **mean squared error** (MSE) averages the squared errors: `L(w, b) = (1/n) Σ (w·xᵢ + b - yᵢ)²`. Squaring makes all errors positive and punishes large ones more.

**The gradient.** Using the chain rule: `∂L/∂w = (2/n) Σ (w·xᵢ + b - yᵢ) · xᵢ` and `∂L/∂b = (2/n) Σ (w·xᵢ + b - yᵢ)`. Each is a short, vectorised NumPy expression.

**The update.** `w ← w - lr · ∂L/∂w`, `b ← b - lr · ∂L/∂b`. Repeat for many steps. The loss should fall steadily. If it does not, something is wrong.

**The learning rate.** Too small: training crawls. Too large: each step overshoots the minimum, the loss grows, and the parameters explode to `inf` or `nan`. The right value depends on the scale of your data, which brings us to:

**Feature scaling.** If distance is measured in kilometres from 1 to 50 and the cost is in thousands of naira, the loss surface is a long narrow valley and gradient descent zig-zags. Standardising the inputs (subtract the mean, divide by the standard deviation) makes the surface rounder, so one learning rate works well. You then convert the learned parameters back to the original units. The reference solution to exercise E04 does exactly this.

**Closed form versus iterative.** For a line, there is also an exact formula (the normal equation / least squares). We use gradient descent anyway because it scales to models that have no formula, and because the habits it teaches (watch the loss, tune the rate, scale features) are the habits of deep learning.

**Diagnosing.** Plot loss against step. A smooth decline that flattens means converged. A rising or oscillating curve means the rate is too high. A decline that is still falling at the end means you need more steps or a higher rate. Always compare your answer with the closed-form solution (`np.polyfit(x, y, 1)`) to confirm your implementation.

## Technical example

```python
import numpy as np

def fit_line(x, y, lr=0.1, steps=2000):
    mx, sx = x.mean(), x.std()
    xs = (x - mx) / sx                      # standardise
    w = b = 0.0
    n = len(xs)
    for _ in range(steps):
        err = w * xs + b - y
        w -= lr * (2 / n) * (err @ xs)
        b -= lr * (2 / n) * err.sum()
    return w / sx, b - w * mx / sx          # back to original units

rng = np.random.default_rng(0)
x = rng.uniform(1, 50, 200)
y = 120 * x + 800 + rng.normal(0, 1, 200)   # synthetic: cost = 120/km + 800
print(fit_line(x, y), np.polyfit(x, y, 1))  # should agree closely
```

## Real-life scenario

A courier company in Makurdi wants to quote a delivery price before the rider leaves. A manager notes distance and the final cost of 200 past deliveries and fits a line. The slope is the price per kilometre and the intercept is the fixed cost of dispatching a rider. Quotes now take seconds instead of a phone call.

*What if the data contain a few deliveries with a 10x cost because of a breakdown?* Squared error gives those points huge influence, and the line tilts to chase them. Look at residuals, consider removing or capping obvious outliers, and treat the model's predictions as a guide, not a guarantee. The project asks you to report how well the line fits and where it fails.

## Common mistakes

- Not scaling features, then blaming the learning rate.
- Never plotting or printing the loss.
- Choosing steps by guessing, not by watching convergence.
- Forgetting to convert parameters back to original units.

## Check yourself

1. Write the update rule for `w` and explain each symbol.
2. What happens to the loss if the learning rate is far too large?
3. Why standardise the input before descent?
4. How do you confirm your gradient descent is correct without trusting it?
