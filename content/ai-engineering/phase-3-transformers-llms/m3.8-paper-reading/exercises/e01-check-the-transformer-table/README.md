# E01. Check the numbers in "Attention Is All You Need"

**Scenario.** Table 3 of the Transformer paper lists model variants with their number of parameters: 65 million for the base model, 213 million for the big one. A careful reader does not just copy such numbers. You rebuild them from the hyperparameters in the same table, and find out what agrees and what does not.

Only the Python standard library is needed. The model is the original encoder-decoder: `N` encoder layers and `N` decoder layers of width `d`, `h` heads with `d_k` numbers for queries and keys and `d_v` for values, a feed-forward part of width `d_ff`, and one token table of `vocab × d` numbers shared by the encoder, the decoder and the output (section 3.4 of the paper).

**Task.** Count weights **and** biases.

- `attention_params(d, h, d_k, d_v)`: query and key matrices `d × (h·d_k)` with biases, a value matrix `d × (h·d_v)` with bias, and the output matrix `(h·d_v) × d` with bias.
- `feed_forward_params(d, d_ff)`: two matrices with biases.
- `layer_params(d, d_ff, h, d_k, d_v, decoder=False)`: an encoder layer has one attention block, the feed-forward part and two layer norms of `2·d` numbers each. A decoder layer has two attention blocks (self and cross attention), the feed-forward part and three layer norms.
- `transformer_params(N, d, d_ff, h, d_k, d_v, vocab)`: all layers plus the shared table.
- `vocab_range(N, d, d_ff, h, d_k, d_v, reported_millions)`: the table rounds to whole millions, so the true total is within ±0.5 million of the reported number. Return the range of vocabulary sizes, rounded to whole numbers, that would make your count land in that interval: `(low, high)`.

**What if** the counts do not match the paper? Here they do not, quite. With the vocabulary of "about 37000" that the paper states, the base model has 63 million parameters, not 65. The base rows imply about 40,000 to 42,000 tokens, the big model about 36,000. But the **differences** between rows (8 layers against 2, a wider feed-forward part) match within rounding. Note in your summary what you can trust in a table and what you cannot, without accusing anyone: a different vocabulary, or a different way of counting, would explain it.
