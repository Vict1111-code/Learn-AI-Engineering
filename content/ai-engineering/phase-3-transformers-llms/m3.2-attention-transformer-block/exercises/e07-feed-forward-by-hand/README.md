# E07. The feed-forward part, by hand
**Scenario.** Half of every block is a small, ordinary neural network: the feed-forward part. It takes each token alone, widens it to four times its size, bends it with an activation, and narrows it back. A school in Enugu uses a tiny version of the same idea to flag pupils who need extra lessons, from a maths mark and a science mark. You write the neuron first, then the layer, then the feed-forward part of GPT-2, and you prove that it never mixes tokens.

Only NumPy is needed.

**Task.**

- `neuron(x, w, b, activation="sigmoid")`: one neuron: `x @ w + b`, then the activation. `"sigmoid"` is `1 / (1 + e^-z)`, `"relu"` is `max(0, z)`, `"identity"` returns `z`. Raise `ValueError` for any other name. `x` may be one input `(d,)` or many `(n, d)`.
- `gelu(z)`: the smooth activation of GPT-2, in its tanh form: `0.5 z (1 + tanh(sqrt(2 / pi) (z + 0.044715 z³)))`.
- `dense(x, W, b)`: a layer of neurons without activation, `x @ W + b`. `x` is `(..., d_in)`, `W` is `(d_in, d_out)` and `b` is `(d_out,)`.
- `feed_forward(x, w1, b1, w2, b2)`: `dense(gelu(dense(x, w1, b1)), w2, b2)`. For `x` of shape `(batch, tokens, d)` the output has the same shape.
- `one_token_at_a_time(x, w1, b1, w2, b2)`: the same result, computed by a Python loop over every token of `x` `(batch, tokens, d)` separately. It exists to prove a point: the tokens do not talk to each other here.
- `ff_parameters(d, hidden=None)`: the number of weights and biases of `feed_forward`. Without `hidden`, use `4 * d`.

**Why this is a piece of the project.** In the annotated block, the feed-forward part gets its own section. You can now write its shapes and its parameter count from your own code.

**What if** you leave out the activation? Two `dense` layers in a row are just one larger `dense` layer in disguise: `(x W1 + b1) W2 + b2` is `x (W1 W2) + (b1 W2 + b2)`. The bend in the middle is what lets the part learn anything that a single matrix cannot. One test checks this with numbers.

*Adapted from the 01 Edu subject [Neural Networks, exercises 1, 2 and 4](https://github.com/Vict1111-code/learning-platform/tree/0e88e4c87d960f463293d0ae1dd7b4a582b21ca6/curriculum/09-Artificial-Intelligence/neural-networks), rewritten for this course.*
