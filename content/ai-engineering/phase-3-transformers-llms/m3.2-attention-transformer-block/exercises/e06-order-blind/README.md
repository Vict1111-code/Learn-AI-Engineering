# E06. Attention is order-blind
**Scenario.** A payments chatbot must tell "Ada pays Musa" from "Musa pays Ada". Lesson 3 says that attention alone cannot. Your team lead wants proof in code, not a claim, and also asks a harder question: does a *causal* mask, where each word only looks back, already give away the order?

Only NumPy is needed. `table` is an embedding table `(vocab, d)`, and `weights` is a tuple `(wq, wk, wv)` of matrices `(d, d)`.

**Task.**

- `self_attention(x, wq, wk, wv, causal=False)`: `x` is `(t, d)`. Queries, keys and values are `x @ wq`, `x @ wk` and `x @ wv`. Scaled scores, softmax over each row, and the weighted sum of values. With `causal=True`, token `i` may only look at tokens `0 ... i`. Returns `(t, d)`.
- `embed(ids, table, positions=None)`: the rows of `table` for the token numbers `ids`, plus the first `len(ids)` rows of `positions` if it is given.
- `sentence_vector(ids, table, weights, positions=None, causal=False)`: embed, run `self_attention`, and take the **mean** over the tokens. One vector `(d,)` for the whole sentence.
- `tells_apart(ids_a, ids_b, table, weights, positions=None, causal=False)`: `True` if the two sentence vectors differ by more than `1e-9` at any place.
- `shuffled_rows_match(x, order, weights)`: `True` if attention of the shuffled rows `x[order]` equals the shuffled output, `self_attention(x)[order]`, within `1e-9`. This is the exact meaning of "order-blind": shuffle the input, and the output is shuffled the same way, and nothing else changes.

**Why this is a piece of the project.** The notes of your annotated block must say why positions are there. This exercise is the test that proves it.

**What if** you add positions? Then `tells_apart` says yes. And with a causal mask it says yes even without positions: the first word can only see itself, the last one sees everybody, so the mask itself carries some order. Some research models train with no positions at all for this reason, but most use rotary positions, as in E03.
