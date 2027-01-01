# E07. The counting baseline
**Scenario.** Your GPT reaches a loss of 3.5 per token after an hour of training. Is that good? Nobody can say without a baseline. The cheapest honest one is a **bigram model**: count how often each token follows each other token in the training text, and turn the counts into probabilities. It trains in a second. If your GPT cannot beat it, something is wrong with the GPT.

Only NumPy is needed. Tokens are whole numbers from `0` to `vocab - 1`.

**Task.**

- `bigram_counts(tokens, vocab)`: an integer array `(vocab, vocab)`. Cell `[a, b]` counts how often `b` directly follows `a`. Raise `ValueError` for a token outside `0 ... vocab - 1`.
- `bigram_probs(counts, alpha=1.0)`: add `alpha` to every cell (so that no pair has probability 0), then divide each row by its sum. Each row is now "what comes after `a`". With `alpha = 0`, a row without any count would divide by zero; make such a row uniform instead.
- `bigram_loss(probs, tokens)`: the mean of `-log probs[a, b]` over all neighbouring pairs `(a, b)` of `tokens`, in nats. Raise `ValueError` for fewer than two tokens.
- `greedy_continue(probs, start, n)`: starting from the token `start`, add `n` tokens, each time the most probable next one (the lowest number for equal probabilities). Returns the list with `start` first, `n + 1` numbers.

**Why this is a piece of the project.** Your project compares your GPT with baselines fairly: the same validation text, the same tokens, loss per token and bits per character. The bigram model is the first row of that table.

**What if** you set `alpha = 0`? On the training text the loss goes down. On new text, the first pair that never appeared in training gets probability 0, and the loss is infinite. Smoothing is the price for being ready for the unseen.

**What if** you look at `greedy_continue`? The bigram model writes in short circles, because it only ever sees the last token. Your GPT sees a whole window. That difference, in numbers, is what the model has learned beyond counting.
