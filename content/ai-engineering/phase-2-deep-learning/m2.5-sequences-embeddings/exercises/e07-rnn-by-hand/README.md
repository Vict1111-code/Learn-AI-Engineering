# E07. An RNN by hand, in NumPy

**Scenario.** A bank's SMS team in Lagos wants a model that suggests the next letter while an agent types a customer's transaction code. Before anybody opens PyTorch, the lead asks you to write the forward pass of a character RNN yourself, with plain arrays, so that the whole team can see that there is no magic inside: a table lookup, one small formula repeated, and a softmax.

**Task.** `ids` is a list of character numbers. `E` is the embedding table `(V, D)`, `Wx` is `(D, H)`, `Wh` is `(H, H)`, `b` is `(H,)`, `Wy` is `(H, V)` and `by` is `(V,)`.

- `one_hot(ids, V)`: an array of shape `(len(ids), V)` with a single 1.0 per row. (You will see in the tests that `one_hot(ids, V) @ E` equals `E[ids]`: a lookup *is* a matrix product.)
- `rnn_forward(ids, E, Wx, Wh, b, h0=None)`: for each position `t`, `x = E[ids[t]]` and `h = tanh(x @ Wx + h_previous @ Wh + b)`. Start from `h0`, or from zeros if it is `None`. Return all hidden states as an array of shape `(len(ids), H)`. An empty `ids` gives shape `(0, H)`.
- `next_probs(h, Wy, by, temperature=1.0)`: the probabilities of the next character, `softmax((h @ Wy + by) / temperature)`. Subtract the maximum before `exp`, so that large scores do not overflow. `temperature == 0` means: probability 1.0 for the largest score (the first one if several are equal) and 0 elsewhere.
- `sequence_loss(ids, E, Wx, Wh, b, Wy, by)`: the mean cross-entropy (natural log) of predicting `ids[t + 1]` from the hidden state at `t`, for `t = 0 … len(ids) − 2`. Raise `ValueError` if `ids` has fewer than 2 items.

**What if** all weights are zero? Every hidden state is 0, every score is the same, and the loss is exactly `log(V)`: the "guessing" baseline of example 4. Use it as a check: an untrained model must start near `log(V)`.

**What if** you used a different `Wh` at each position? The model could not read a text longer than the one it was trained on. Using the same weights at every step is what lets an RNN read any length, and it is also why its gradient is a long product (lesson 4, and exercise 8).

**Why this is a piece of the project.** This is the forward pass of E04 without PyTorch. When your trained E04 model gives a strange sample, you can copy its weights into these functions and check each step by hand.
