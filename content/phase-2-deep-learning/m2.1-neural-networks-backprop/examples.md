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
