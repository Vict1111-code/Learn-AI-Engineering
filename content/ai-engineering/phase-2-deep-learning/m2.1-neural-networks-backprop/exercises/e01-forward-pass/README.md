# E01. A network is a few matrix products
**Scenario.** A delivery app wants to run a small trained network on cheap phones, without installing a deep learning library. You are given the weights. You only have to compute the answer, for many orders at once, and tell the team how much memory it needs.

**Task.** Rows are examples. A network is a list of layers, each a pair `(W, b)` with `W` of shape `(inputs, outputs)` and `b` of shape `(outputs,)`.

- `activate(z, name)`: apply `"relu"`, `"tanh"`, `"sigmoid"` or `"linear"` to an array. Raise `ValueError` for any other name. Sigmoid must give no overflow warning for inputs such as `-1000`.
- `forward(X, layers, hidden="relu", output="linear")`: return the output for all rows. Use `hidden` after every layer except the last, and `output` after the last.
- `count_parameters(layers)`: weights plus biases, as an `int`.
- `init_layers(sizes, seed=0)`: for `sizes=[2, 8, 1]` return two layers. Draw weights from a normal distribution with standard deviation `sqrt(2 / inputs)`, using `np.random.default_rng(seed)`. Biases are zero.

Do not loop over the rows.

**What if** you forgot the hidden activation? Nothing would crash. The network would simply be a straight-line model with extra steps, and one of the tests shows it.
