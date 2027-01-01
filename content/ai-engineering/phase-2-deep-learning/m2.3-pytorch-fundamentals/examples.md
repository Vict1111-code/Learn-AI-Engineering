# Worked examples: PyTorch fundamentals

The numbers come from the lesson snippets and from my own run of the project. Lesson data is synthetic. The project data is real.

## Example 1. A loss that falls and a model that knows nothing

With a missing `squeeze`, the loss went from 13.8 to 5.23 and stopped. All three weights were 0.0 instead of 2.0, -1.0 and 0.5.

**Scenario.** Your regression model predicts almost the same number for everybody. *What do you check before changing the model?* Print the shapes of `pred` and `y` just before the loss. `(200, 1)` and `(200,)` explain everything.

## Example 2. Which shape comes out?

```python
# Run this in a real terminal on your own computer: it needs PyTorch, which the browser does not have.
import torch

a = torch.zeros(8, 1, 5)
b = torch.zeros(7, 1)
print(tuple((a - b).shape))
print(tuple((torch.zeros(32, 1) - torch.zeros(32)).shape))
print(tuple(torch.zeros(2, 3, 4).permute(2, 0, 1).shape), tuple(torch.zeros(2, 3, 4).flatten(0, 1).shape))
```

It prints:

```text
(8, 7, 5)
(32, 32)
(4, 2, 3) (6, 4)
```

**Scenario.** *What if you guess before running it?* Do that, on paper, every day for a week. Ten minutes a day makes most shape errors obvious at first sight.

## Example 3. 18 parameters instead of 114

A model with its layers in a plain list reached an accuracy of 0.73. With `ModuleList` it reached 1.00. Nothing crashed in either case.

**Scenario.** A model learns "a little". *What is the ten-second check?* Count its parameters and compare the number with your paper.

## Example 4. The class that was forgotten

Trained on a sorted file without shuffling: 0.27 on class 0 and 0.98 on class 1. With shuffling: 0.80 and 0.82.

**Scenario.** The average accuracy is 0.62, and somebody suggests a larger model. *What would you show them?* Accuracy per class, and the labels of the last batch of an epoch.

## Example 5. The first step after a restart

With the optimizer state, the first step after a restart had an average size of 0.0019. Without it, the size was 0.0100, about five times as large.

**Scenario.** The loss curve of a colleague has a small bump every night at 2 a.m. *What happens at 2 a.m.?* The machine restarts, and the checkpoint contains only the weights.

## Example 6. When the network does not win

On the project's `cancer` table, logistic regression reached 0.974 and a small network 0.970, as a mean over 5 seeds. On `digits` it was 0.975 against 0.976.

**Scenario.** Your manager asks for "deep learning" on a table with 569 rows. *What do you recommend?* The simple model, with these numbers. Then name the cases where the network will pay off: images, sound, text, or far more data.
