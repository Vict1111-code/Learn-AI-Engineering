# E02. Train your own tokenizer
**Scenario.** A language model reads numbers, one per token. With one number per byte, the texts become very long. With one number per word, it meets unknown words every day. **Byte pair encoding (BPE)** finds the middle by itself: start with bytes, and again and again join the most frequent pair into a new token.

**Task.** Numbers 0 to 255 are the bytes. The first merge creates token 256, the next one 257, and so on.

- `train(text, vocab_size)`: return the list of merges, each a pair `(a, b)`, in the order in which they were learned. There are at most `vocab_size - 256`. Take the most frequent pair, and the smaller one for equal counts. Stop early when no pair occurs at least twice. Raise `ValueError` if `vocab_size < 256`.
- `build_vocab(merges)`: a dict from token number to its `bytes`.
- `encode(text, merges)`: the token numbers of a text. Apply the merges in the order in which they were **learned**, not in the order in which they appear in the text.
- `decode(ids, merges)`: back to the text. Invalid UTF-8 becomes `"�"`. Raise `ValueError` for an unknown number.

For every text, `decode(encode(text, merges), merges) == text` must hold, also for texts that have nothing in common with the training text.

**What if** you applied the merges in a different order? The text would still come back correctly, but with other tokens. The model was trained with one way of cutting. With another way, it reads something it has never seen.
