# E01. From block to GPT
**Scenario.** You have a block. A model needs four more things: a table that turns tokens into vectors, a stack of blocks, a last normalization, and an output that scores every token of the vocabulary. The small decisions here decide whether training starts well.

This exercise needs PyTorch and runs on your own computer. `Block` is given. It is yours from Module 3.2, with rotary positions inside.

**Task.** `Config` holds `vocab`, `context`, `d`, `heads` and `layers`.

`class GPT(nn.Module)` with `__init__(self, config)`:

- `self.config`, `self.embed` (an `nn.Embedding`), `self.blocks` (an `nn.ModuleList`), `self.norm` (an `nn.RMSNorm`) and `self.head` (a linear layer without bias).
- **Tied weights:** `head` and `embed` use the *same* parameter.
- **Starting values:** every weight with two dimensions is normal with a spread of 0.02. The last matrix of each worker, `attention_out` and `down` in every block, gets a smaller spread: `0.02 / sqrt(2 * layers)`.
- `forward(self, tokens, targets=None)`: `tokens` is `(batch, t)`. Returns `(logits, loss)`, with logits `(batch, t, vocab)`. Without targets, the loss is `None`. With targets of the same shape, it is the mean cross-entropy. The target -1 means "do not count this place".
- If `t` is larger than `context`, raise `ValueError`.

Also write `count(config)`: the number of parameters **by calculation**, with the shared table counted once.

**What if** the starting values were ten times larger? The scores of an untrained model would be large and wrong. The first loss would be far above `log(vocab)`, and the first hundred steps would only repair this. Compare the first loss with `log(vocab)` in every project: it takes a second and finds many bugs.
