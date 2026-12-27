# E02. The baseline you must beat

**Scenario.** Before any model, you work out what "do nothing clever" scores, so you know whether your model actually learned anything (lesson 3). The simplest baseline always predicts the most common label.

**Task.** Write `baseline(y)` where `y` is a list of integer labels.

- Return a dict `{"label": L, "accuracy": a}`.
- `L` is the most frequent label. If two labels tie, choose the smaller label.
- `a` is the fraction of `y` equal to `L`, as a float.
- For empty `y`, return `{"label": None, "accuracy": 0.0}`.

**Hints.** `collections.Counter(y)` counts labels. To break ties toward the smaller label, sort the items by `(-count, label)` and take the first. Accuracy is `count / len(y)`.

**What if** you reported this accuracy as your model's success? On data that is 95% one class, the baseline scores 0.95 while catching none of the rare class. A real model has to beat the baseline on the measure that matters, not tie it on accuracy.

**This is a piece of the project.** Your model's score means nothing until it is next to this one.
