# E04. Reach the floor
**Scenario.** With real text, you never know how good a model *could* be. So you test your training on an invented language first, one for which the best possible loss can be calculated. If your training reaches this floor, model, data, loop and measurement all work. If not, you find the bug here in seconds, and not later in hours.

This exercise needs PyTorch and runs on your own computer, in about a minute.

**The language.** Each sentence is: a start token, a **name** (one of 8), some fillers (after each one, a coin decides if another follows; none is possible too), a **verb** (one of 4), and then **the same name again**. The last word can always be predicted, but only by someone who remembers the beginning.

`make_text`, `FLOOR` and `Model` are given. The model is built from ready-made PyTorch layers, so that your own GPT from E01 stays yours.

**Task.**

- `fit(data, steps=600, context=32, batch=32, lr=3e-3, seed=0)`: creates a `Model(context)` and trains it on random windows of `data` with AdamW. Use a warm-up and a falling learning rate, as in E03, and clip the gradient. Returns the model in evaluation mode. The same seed gives the same model. The tests demand a loss that is at most 4% above the floor, on new text.
- `generate(model, tokens, n, temperature=1.0, generator=None)`: `tokens` is a list. Returns the list with `n` new tokens at the end.
  - If the text is longer than `model.context`, show the model only the last `context` tokens.
  - `temperature=0` always takes the most probable token. Otherwise divide the scores by the temperature and draw with `torch.multinomial(..., generator=generator)`.
- `grammatical(tokens)`: the share of correct sentences. Cut the text at each start token. Leave out everything before the first start token, and leave out the last sentence, since it may be unfinished. A sentence is correct if it follows the rules above exactly. Return 0.0 if no sentence is left.

**What if** your loss were *below* the floor? Then you have made a discovery, or rather a mistake: a model cannot be better than the floor on new text. The usual reason is a leak from the future.
