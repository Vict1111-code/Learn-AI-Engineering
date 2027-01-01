# E07. Neurons that stopped listening
**Scenario.** A teammate's network of 64 hidden neurons "trains, but like a network of 10". No error, no `nan`. You suspect that most neurons have stopped passing any signal back. A ReLU neuron whose input is negative for every example gives 0 and a slope of 0: it is **dead**, and no gradient will ever wake it. A tanh neuron that is always near -1 or +1 is **saturated**: its slope is almost 0, so it learns very slowly. You write a health check that runs on one batch and names the sick neurons.

**Task.** Write, with NumPy. `X` is `(rows, inputs)`, `W` is `(inputs, units)`, `b` is `(units,)`.

- `dead_relu_units(X, W, b)`: the sorted list of unit numbers (Python `int`s) whose input `X @ W + b` is `<= 0` for **every** row of the batch.
- `saturated_share(X, W, b, threshold=0.99)`: for a tanh layer, a 1-D array with, for each unit, the share of rows where `|tanh(X @ W + b)| > threshold`.
- `mean_slope(X, W, b, activation)`: for `"relu"` the slope is 1 where the input is `> 0` and 0 elsewhere; for `"tanh"` it is `1 - tanh(z)**2`. Return the mean slope over all rows and units, as a `float`. Raise `ValueError` for any other activation.
- `health_report(X, W, b)`: a dict `{"units": ..., "dead": ..., "dead_share": ...}` for a ReLU layer, where `dead` is the number of dead units and `dead_share` is `dead / units`.

**Why this is a piece of the project.** The project report asks for "one thing that broke, and how you found it". A dead-unit count printed once per epoch is the quickest way to find the most common silent failure of ReLU networks.

**What if** the starting biases were set to -5, "to keep things small"? With inputs of normal size, almost every unit begins dead (57 of 64 in the last test), and the network never recovers. A small positive or zero bias, and weights of the right size (lesson 4 of module 2.2), keep units alive at the start.
