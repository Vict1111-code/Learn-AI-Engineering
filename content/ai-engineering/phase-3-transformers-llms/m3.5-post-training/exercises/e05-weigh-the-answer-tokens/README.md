# E05. Weigh the answer tokens

**Scenario.** Kemi trains an assistant for a microfinance bank in Ibadan. Most answers are one line ("Your loan is due on Friday."), but a few are long explanations of interest and fees. The training loop prints one loss per batch, and it falls nicely. Then Kemi notices that the short answers barely improve. The reason is one line of code: *how* the loss of the answer tokens is averaged. You write both ways, and see who each one listens to.

Only NumPy is needed.

**The data.** A batch has `rows` chats of `t` tokens. `logprobs` has the shape `(rows, t, vocab)`: the model's log-probabilities, already lined up so that `logprobs[r, j]` scores the token `labels[r, j]`. `labels` has the shape `(rows, t)` and holds a token id where the token counts, and `-1` where it does not (questions, role tokens, padding), exactly as in E01.

**Task.**

- `token_losses(logprobs, labels)`: an array `(rows, t)` with `−log p(label)` where the label counts, and `0.0` where it is `-1`. Careful: `-1` is a valid index in NumPy (the last token of the vocabulary). It must never be read.
- `mean_over_tokens(losses, labels)`: the sum of all counted losses divided by the number of counted tokens in the whole batch. Raise `ValueError` if no token counts.
- `mean_over_examples(losses, labels)`: first the mean over the counted tokens of each row, then the mean of those row means. Rows where nothing counts are left out. Raise `ValueError` if no token counts at all.
- `weights(labels)`: a list of floats, one per row: the share of the batch loss that each row gets with `mean_over_tokens`. That is the row's number of counted tokens divided by all counted tokens.

**Why this is a piece of the project.** In the project you fine-tune your GPT on answers of very different lengths. Say in your report which of the two means you used, and why.

**What if** one answer in a batch has 900 tokens and seven have 10? With the mean over tokens, the long answer gets about 93 % of the weight, and the model mostly learns to write long explanations. With the mean over examples, each answer gets one eighth. Neither is wrong, but you should choose on purpose.
