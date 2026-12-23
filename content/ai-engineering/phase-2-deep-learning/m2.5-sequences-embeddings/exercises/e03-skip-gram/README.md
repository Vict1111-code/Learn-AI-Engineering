# E03. Skip-gram: learn by guessing neighbours
**Scenario.** Counting needs a table of all words times all words. With a vocabulary of 200,000 that is 40 billion entries. Skip-gram learns the same kind of vectors from a stream of pairs, and never builds the table. The idea behind it, "pull real pairs together and push random pairs apart", will come back when you train embedding models for search.

**Task.**

- `SkipGram(vocab, dim)`, a `nn.Module` with two embeddings, `centre` and `context`, both of shape `(vocab, dim)`. Start `centre` with uniform random numbers between `-0.5/dim` and `0.5/dim`, and `context` with zeros.
- `forward(c, pos, neg)`: `c` `(B,)` are centre words, `pos` `(B,)` real neighbours, `neg` `(B, K)` random words. Return **one number**, the mean over the batch of

  `-logsigmoid(c · pos) - sum over K of logsigmoid(-(c · neg))`

- `subsample_mask(ids, counts, t, generator)`: drop very frequent words at random. For each id, keep it with the probability `min(1, sqrt(t / share))`, where `share` is the word's count divided by the sum of all counts. Return a `bool` tensor.
- `train_skipgram(pairs, counts, dim, steps, batch=256, k=5, lr=0.01, seed=0)`: `pairs` is an `(N, 2)` tensor of (centre, context). In every step take `batch` random pairs, draw `k` negatives per pair with probabilities proportional to `counts ** 0.75`, and update with Adam. Return the centre vectors, scaled to length 1, without gradients.

**What if** there were no negatives? The loss would be happy if all words had the same huge vector: every pair would look like a perfect match. The random words are what gives the space its shape.
