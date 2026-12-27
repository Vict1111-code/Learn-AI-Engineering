# E03. Measuring drift

**Scenario.** A model is trained on the world as it was. When the inputs change (new products, a new customer group, a change upstream), its accuracy can fall long before anyone measures it, because labels arrive late. **Drift metrics** compare recent inputs or predictions with a reference period, and they are available at once. You build three common ones.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`.

- `bin_edges(reference, bins)`: cut points that split the sorted `reference` values into `bins` groups of (nearly) equal size: for `i` in `1 .. bins-1`, the value at position `int(i * len(reference) / bins)` of the sorted list.
- `shares(values, edges)`: the share of `values` in each bin, where a value `v` goes in bin `k` = the number of edges that are `<= v`. A share of 0 is replaced by `0.0001` so logarithms work. Returns a list of `len(edges) + 1` floats.
- `psi(reference, current, bins=10)`: the **population stability index**: with edges from the reference, `sum((c - r) * ln(c / r))` over the bins' shares, rounded to 4 places. A common reading: under 0.1 stable, 0.1 to 0.25 some change, over 0.25 a major shift.
- `ks(a, b)`: the two-sample **Kolmogorov-Smirnov statistic**: the largest gap between the two empirical cumulative distributions, checked at every value in either list, rounded to 4 places.
- `oov_rate(vocab, texts)`: the share of words (lower-cased, split on whitespace) in `texts` that are not in the set `vocab`, rounded to 4 places; 0.0 if there are no words.

**What if** the inputs drift but the model's predictions do not? It can happen: a new kind of ticket, written in words the model has never seen, still gets routed somewhere, and the mix of predicted teams can look normal. That is why you watch the inputs as well as the outputs, and accuracy as soon as labels arrive.
