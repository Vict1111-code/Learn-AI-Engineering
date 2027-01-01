# E05. One neuron, then three
**Scenario.** A solar-kit shop in Kano sells home systems on a pay-as-you-go plan. An analyst trained a very small network in a spreadsheet and sent the weights by message: two hidden neurons and one output neuron. The shop's app must compute the same answers in Python, for one customer at a time and for the whole customer list at once. One version answers "will this customer finish paying?" (a chance between 0 and 1). A second version answers "how many kWh will this customer use next month?" (any number), so its last neuron must not squash the result.

**Task.** Write, with NumPy:

- `neuron(inputs, weights, bias, activation="sigmoid")`: multiply each input by its weight, add them and the bias, and apply the activation. `"sigmoid"` is `1 / (1 + exp(-z))`, `"identity"` returns `z` unchanged. Return a Python `float`. Raise `ValueError` for any other activation, and when `inputs` and `weights` have different lengths. The sigmoid must not warn for `z = -1000`.
- `tiny_network(inputs, hidden, output, output_activation="sigmoid")`: `hidden` is a list of `(weights, bias)` pairs, one per hidden neuron; every hidden neuron uses the sigmoid. `output` is one `(weights, bias)` pair that reads the hidden outputs in order. Return a `float`.
- `network_rows(X, hidden, output, output_activation="sigmoid")`: the same network for every row of the 2-D array `X` at once, **without a loop over the rows**. Return a 1-D array with one answer per row.

**Why this is a piece of the project.** Your engine in the project computes exactly this forward pass, one value at a time. Having a plain NumPy version that you trust lets you check the engine's output on the same weights.

**What if** the kWh version kept a sigmoid on its last neuron? Every prediction would be squeezed between 0 and 1 kWh, and the loss would never get small, however long you trained. The only change between a yes/no network and a number network is the activation of the last neuron.

*Adapted from the 01 Edu subject [neural-networks, exercises 1, 2 and 5](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/neural-networks), rewritten for this course.*
