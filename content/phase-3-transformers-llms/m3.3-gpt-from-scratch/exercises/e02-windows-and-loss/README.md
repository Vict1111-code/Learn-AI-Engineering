# E02. Windows, and a loss you can compare
**Scenario.** Two colleagues compare their models. One reports a loss of 1.6, the other one of 4.4. The first one opens a bottle of champagne. But his model predicts single letters, and hers predicts tokens of three or four letters. Hers is better. You write the tools that would have told them.

**Task.** `data` is a long array of token numbers.

- `random_batch(data, context, batch, rng)`: `batch` random windows. Returns `(x, y)`, both `(batch, context)`. `y` is `x` moved by one: `y[i, j]` is the token that follows `x[i, j]` in the text. Draw all starting points with **one** call of `rng.integers`. Every possible starting point must be able to occur, including the last one.
- `all_windows(data, context)`: for measuring. Windows side by side, from the beginning, without overlap. Returns `(x, y)`. A rest at the end that does not fill a window is left out.
- `cross_entropy(logits, y)`: the **mean** loss in nats. `logits` has the shape `(..., vocab)`, and `y` the same shape without the last dimension. It must work for scores such as 1,000.
- `bits_per_character(loss, tokens, characters)`: `loss` is the mean loss per token in nats, on a text with this many tokens and characters. How many bits does the model need for one character?
- `perplexity(loss)`: `e` to the power of the loss. "The model is as unsure as if it had to choose between this many equal tokens."

If the data is too short for a single window, both window functions raise `ValueError`.

**What if** you measured with random windows? Then every measurement uses other text, and the numbers jump although the model has not changed. For training, chance is good. For measuring, it is not.
