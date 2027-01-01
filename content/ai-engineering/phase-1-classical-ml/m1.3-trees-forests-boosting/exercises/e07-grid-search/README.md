# E07. A small grid search, and the simplest good model
**Scenario.** The team has a forest and two settings to tune: `max_depth` and `min_samples_leaf`. A teammate runs every combination, picks the one with the best validation score, and ships a depth-20 forest that is 0.001 better than a depth-6 one. The deeper forest is slower, harder to explain and more likely to break on new data. You will write the grid search and the rule the project uses: *the simplest model within noise of the best*.

**Task.** Implement, in plain Python (NumPy is allowed):

- `param_grid(grid)`: `grid` is a dict of setting name to a list of values. Return every combination as a list of dicts. Go through the names in **sorted** order, and vary the **last** name fastest, as `itertools.product` does on the value lists.
- `grid_search(score_fn, grid, higher_is_better=True)`: call `score_fn(params)` once for each combination, in the order of `param_grid`. Return `(best_params, best_score, results)`, where `results` is the list of `(params, score)` in that order. On ties keep the first combination.
- `simplest_within(results, tol, complexity, higher_is_better=True)`: find the best score in `results`, keep the combinations whose score is within `tol` of it (at least `best - tol` when higher is better, at most `best + tol` when lower is better), and return the params with the **smallest** `complexity(params)` among them. On ties keep the first.

**Why this is a piece of the project.** The project allows at most two tuned settings per model, tuned on inner validation data, and asks which model you would ship "using the simplest model within noise of the best" rule. These three functions are that procedure; `score_fn` is where your cross-validation goes.

**What if** `score_fn` used the test set? Then the search would pick the setting that fits the test rows best, and the test score would no longer be an honest estimate. The search only ever sees training and validation folds.

*Adapted from the 01 Edu subjects [train-and-evalute-machine-learning-models, exercise 6](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/train-and-evalute-machine-learning-models) and [model-selection-methodology, exercise 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/model-selection-methodology), rewritten for this course.*
