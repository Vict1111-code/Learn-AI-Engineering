# E04. A network that writes, letter by letter
**Scenario.** You will build a language model, small enough to train in seconds. It reads one character at a time, keeps a memory, and guesses the next character. The interface you write here, "text in, scores for the next token out, sample, repeat", is exactly the interface of the large models in Phase 3.

**Task.**

- `rnn_step(x, h, Wx, Wh, b)`: one step of a plain RNN: `tanh(x @ Wx + h @ Wh + b)`. `x` is `(B, D)`, `h` is `(B, H)`, `Wx` is `(D, H)`, `Wh` is `(H, H)`.
- `get_batch(data, T, B, generator)`: `data` is a 1-D tensor of character numbers. Pick `B` random starts and return `(x, y)`, both `(B, T)`, where `y` is `x` moved one place into the future. Every possible start must be able to occur, including the last one.
- `CharRNN(vocab, dim, hidden)`: an embedding, `nn.RNN(batch_first=True)` and a linear layer to the vocabulary. `forward(x, h=None)` returns `(logits, h)`, with logits of shape `(B, T, vocab)`.
- `generate(model, start, n, temperature, generator)`: `start` is a list of numbers. Feed all of it, then sample `n` new ones, one at a time, feeding back **only the newest** together with the memory `h`. Divide the logits by `temperature` before the softmax. `temperature=0` means: always take the largest. Return a list of the `n` new numbers. Record no graph.

**What if** you fed the whole text again for every new character? The result would be the same, and the work would grow with the square of the length. Keeping the memory is the first form of a *cache*, an idea you will meet again as the KV cache in Module 3.6.
