# E04. Five checks before every long run
**Scenario.** After the six broken runs your team agrees on a rule: no training longer than ten minutes without five quick checks. You write them once, for *any* model, and add them to your template from Module 2.3. They take seconds and catch most of the bugs you have just repaired.

**Task.** `X` is a batch of inputs and `y` a batch of class numbers. No function may leave gradients behind: afterwards, every `p.grad` must be `None`. No function may change the weights of the model it receives.

- `first_loss(model, X, y, classes)`: return `(loss, expected)` as floats: the cross-entropy of the untrained model without a graph, and `log(classes)`. The caller compares them.
- `can_memorize(make_model, X, y, steps=300, lr=0.01, target=0.05)`: build a new model with `make_model()`, train it on this one batch with Adam, and return `True` as soon as the loss is below `target`, otherwise `False`.
- `silent_parameters(model, X, y)`: do one backward pass and return the names of all parameters with `requires_grad=True` whose gradient is `None` or completely zero, in the order of `named_parameters()`.
- `mixes_rows(model, X)`: `True` if the output for row 0 depends on any **other** row. Use a gradient: make `X` require one, sum the output of row 0, go backward, and look at which rows of `X` received something. Use the mode the model is in.
- `first_bad_layer(model, X)`: the name of the first layer (a module without children) whose output is not finite, in the order in which the layers **run**, or `None`. Use forward hooks and remove them afterwards, also when an error occurs.

**What if** `mixes_rows` returns `True`? With batch norm in training mode that is normal. In prediction mode it never is: somebody has used `view` or `mean` over the wrong axis, and every customer's result depends on the others.
