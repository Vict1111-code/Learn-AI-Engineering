# Worked examples: CNNs and image classification

The digits and the clothes are real images. The numbers come from the lesson snippets and from my own run of the project.

## Example 1. The camera that moved

Trained on digits in the middle, an MLP fell from 0.92 to 0.13 when the digits stood anywhere. A CNN with a similar number of weights fell from 0.94 to 0.62.

**Scenario.** *What if your camera may move by a few pixels?* Choose the CNN, add random shifts to the training images, and still test with shifted images. The architecture helps, but it does not solve it.

## Example 2. Work out the sizes

```python
def size(n, kernel, stride=1, padding=0):
    return (n + 2 * padding - kernel) // stride + 1

n, field, jump = 28, 1, 1
for name, kernel, stride, padding in (("conv 3", 3, 1, 1), ("conv 3, stride 2", 3, 2, 1), ("conv 3", 3, 1, 1), ("conv 3, stride 2", 3, 2, 1)):
    n = size(n, kernel, stride, padding)
    field, jump = field + (kernel - 1) * jump, jump * stride
    print(f"{name:<17} map {n}x{n}, sees {field} pixels")
```

It prints:

```text
conv 3            map 28x28, sees 3 pixels
conv 3, stride 2  map 14x14, sees 5 pixels
conv 3            map 14x14, sees 9 pixels
conv 3, stride 2  map 7x7, sees 13 pixels
```

**Scenario.** The objects in your photos are 20 pixels wide. *Is this network enough?* No value sees more than 13 pixels before the final average. Add another stage.

## Example 3. Deep and useless, or deep and good

A plain network with 41 layers ended at a loss of 2.30, which is guessing among 10 classes. With shortcuts, the same layers reached 0.31.

**Scenario.** *Your deep network does not learn. What do you print first?* The gradient size of the first layer. Here it was 4e-20 without shortcuts and 3e-04 with them.

## Example 4. Which clothes are mixed up?

My small residual network reached 0.911 on Fashion-MNIST. Recall was 0.983 for bags and 0.747 for shirts. The largest confusion was 104 T-shirts called shirts, and 97 shirts called T-shirts.

**Scenario.** The manager wants "95% overall". *Where is the gain?* Not in bags. Four classes (T-shirt, pullover, coat, shirt) make most of the errors. Better photos of the collar and the buttons would probably help more than a larger network.

## Example 5. When the simple model wins

With 20 photos for each of five new classes: from zero 0.684, frozen features 0.657, fine-tuned 0.712, logistic regression on raw pixels 0.741.

**Scenario.** *What if you had tested only the three networks?* You would have reported fine-tuning as the winner, and missed a better model that trains in a second.

## Example 6. The better score that is worse

A network with a shortcut in its training data scored 0.98 on the normal test set, and 0.82 without the mark. A network trained without the shortcut scored 0.90 and 0.91.

**Scenario.** Two suppliers offer you a model with 98% and one with 90%. *What do you ask for?* A test on your own images, from your own cameras.
