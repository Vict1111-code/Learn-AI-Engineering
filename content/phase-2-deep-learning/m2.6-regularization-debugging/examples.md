# Worked examples: Regularization and debugging

The digits are real data. The other examples use synthetic data with fixed seeds. All numbers come from the lesson snippets.

## Example 1. How much does a brake help?

| Test accuracy, mean of 3 seeds | 100 clean images | 500 images, 40% wrong labels |
|---|---|---|
| Nothing | 0.90 | 0.66 |
| Dropout 0.5 | 0.90 | 0.81 |
| Weight decay 3 | 0.89 | 0.72 |
| Noise on the images | 0.91 | 0.82 |
| Early stopping | 0.90 | 0.90 |
| Ten times more images | 0.97 | not tested |

**Scenario.** Your validation score is disappointing. *What do you try first?* Look at 100 training labels. If many are wrong, early stopping and relabelling will help. If they are clean, get more data.

## Example 2. Two diseases, one number

Double softmax ended at a loss of 0.78, a learning rate that was far too high at 0.80.

**Scenario.** *What if you only see the final loss in a table?* You cannot tell them apart. The largest gradient norm was 0.4 in the first and more than 75,000 in the second.

## Example 3. The floor of the double softmax

```python
import math

for k in (2, 4, 10, 1000):
    best = -math.log(math.e / (math.e + k - 1))
    print(f"{k:>5} classes: guessing {math.log(k):.2f}, best possible with a double softmax {best:.2f}")
```

It prints:

```text
    2 classes: guessing 0.69, best possible with a double softmax 0.31
    4 classes: guessing 1.39, best possible with a double softmax 0.74
   10 classes: guessing 2.30, best possible with a double softmax 1.46
 1000 classes: guessing 6.91, best possible with a double softmax 5.91
```

**Scenario.** A 10-class model is stuck at a loss of 1.47 with an accuracy of 97%. *What do you search for?* The word `softmax` in the model.

## Example 4. The rare class that was too easy

In run 5 of the exercise, the inputs are pure noise. With rows repeated *before* the split, validation shows a balanced accuracy of 0.89. With the split first, 0.48.

**Scenario.** *What if nobody knew that the data was noise?* The model would go into production. The random label test finds this leak in one run: shuffle the labels, and validation is still far too good.

## Example 5. A comment that lies

`h.detach()  # saves memory` was true. It also stopped the first layer from learning. Accuracy: 0.65 with it, 0.94 without.

**Scenario.** The code has a comment, and it looks intentional. *Do you trust it?* Trust the check: which parameters received a gradient?

## Example 6. The right value with a broken gradient

`torch.where(x > 0, x.sqrt(), 0)` returns 0 at `x = 0`, and its gradient there is `nan`.

**Scenario.** The loss of step 812 is fine and the loss of step 813 is `nan`. *Where do you look?* In the *backward* pass of step 812: roots, norms, divisions and `where`. Then switch on anomaly detection for this one batch.
