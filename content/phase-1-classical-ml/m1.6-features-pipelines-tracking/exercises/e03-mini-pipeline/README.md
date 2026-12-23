# E03. Build the pipeline that prevents leakage
**Scenario.** Your team keeps making the same mistake: someone fits a scaler on all rows, then cross-validates. A pipeline fixes this by design. Every step is re-fitted inside every fold, because the pipeline is one object.

A *transformer* has `fit(X, y=None)` returning itself, and `transform(X)`. A *model* has `fit(X, y)` and `predict(X)`.

**Task.** Implement:

- `MiniPipeline(steps)`: `steps` is a list of `(name, object)`; all but the last are transformers and the last is a model. Raise `ValueError` if names repeat or the list is empty.
  - `fit(X, y)`: fit each transformer on the output of the one before, pass the transformed data on, then fit the model. Return `self`.
  - `predict(X)`: `transform` through every transformer **without fitting**, then the model's `predict`.
  - `clone()`: a new `MiniPipeline` with unfitted deep copies. Copy the steps **as they were given to the constructor**, so that cloning a fitted pipeline gives an unfitted one.
- `cross_val_scores(pipeline, X, y, folds, metric)`: for each distinct fold number in sorted order, `clone()` the pipeline, fit it on the other folds, and score `metric(y_held, predictions)`. Return a list. The pipeline passed in must stay unfitted.

**What if** you reused one fitted object across folds? Whatever it remembered from the previous fold, which includes the rows you are about to score, could carry over.
