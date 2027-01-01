# E06. A model summary, and the right last layer
**Scenario.** A hospital in Enugu has three small projects on its data team's board: predict how many days a patient stays (a number), predict whether a patient comes back within 30 days (yes or no), and sort lab requests into 5 departments. A junior colleague wrote the three model plans as lists of layers and wants a review before anything trains. You write the summary that frameworks print (shapes and parameter counts per layer) and a checker for the most common design error: the wrong size or activation of the last layer for the task.

**Task.** A plan is `n_inputs` and a list of layers `(units, activation)`, where each layer is fully connected to the one before, with a bias. Activations are names such as `"relu"`, `"sigmoid"`, `"softmax"`, `"linear"`.

- `summary(n_inputs, layers)`: a list of dicts, one per layer, `{"name": "dense_1", "units": ..., "activation": ..., "params": ...}`, numbered from 1. A layer with `u` units after a layer (or input) of size `i` has `i * u + u` parameters. Raise `ValueError` if `n_inputs` or any `units` is below 1.
- `total_params(n_inputs, layers)`: the sum of the `params` of the summary, as an `int`.
- `check_head(layers, task, n_classes=None)`: a list of problems (strings), empty when the last layer fits the task. The rules:
  - `"regression"`: 1 unit and `"linear"` activation
  - `"binary"`: 1 unit and `"sigmoid"`
  - `"multiclass"`: `n_classes` units (at least 3) and `"softmax"`
  Return one problem for a wrong size and one for a wrong activation, each naming what was expected, for example `"expected 5 units, found 1"` and `"expected softmax, found sigmoid"`. Raise `ValueError` for an unknown task, or for `"multiclass"` without `n_classes >= 3`.

**Why this is a piece of the project.** Your template prints the model and its parameter count at the start of every run. When a number differs from the one you computed on paper, a layer is missing or not registered, which is example 3 of this module.

**What if** the 5-department model ended with 5 units and a sigmoid? It would train, and every department would get its own independent "yes" chance, so the five numbers would not add up to 1. For one-of-five choices use softmax, and in PyTorch give `nn.CrossEntropyLoss` the raw logits: it applies the softmax itself.

*Adapted from the 01 Edu subjects [keras, exercises 2 and 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/keras) and [keras-2, exercise 3](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/keras-2), rewritten for this course.*
