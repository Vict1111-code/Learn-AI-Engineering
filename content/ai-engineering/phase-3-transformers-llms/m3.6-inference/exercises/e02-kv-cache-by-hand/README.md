# E02. A KV cache by hand
**Scenario.** Your GPT writes one token at a time. Each time, it calculates the keys and values of *every* earlier token again, although they have not changed. For a reply of 500 tokens, that is 500 times the same work for the first token. A **KV cache** stores the keys and values once and only adds the new ones. You build it for one attention layer in NumPy first, where every number can be checked, and you calculate what it costs in memory.

Only NumPy is needed.

**Task.** One head. `x` has the shape `(tokens, d)`, and `wq`, `wk`, `wv` are `(d, d)`. No positions.

- `attention(x, wq, wk, wv)`: causal attention over all tokens at once, as in Module 3.2. Returns `(tokens, d)`.
- `class Cache`: holds `keys` and `values`, both of shape `(tokens so far, d)`, and starts empty with shape `(0, d)`. `Cache(d)` creates it. `len(cache)` is the number of stored tokens.
- `step(x_new, cache, wq, wk, wv)`: `x_new` holds one or more **new** tokens, `(n, d)`. Append their keys and values to the cache, then let each new token look at all stored tokens up to and including itself. Returns the outputs for the new tokens only, `(n, d)`. This must work for a first call with a whole prompt (the **prefill**) and for later calls with one token each (the **decode**).
- `kv_cache_bytes(layers, kv_heads, head_dim, tokens, batch=1, bytes_per_number=2)`: keys **and** values, for every layer, every key-value head and every token of every sequence.
- `max_tokens(free_bytes, layers, kv_heads, head_dim, bytes_per_number=2)`: how many tokens, in total over all sequences, fit into that much memory. A whole number.

**What if** a prompt of 3 tokens is followed by a step with 2 tokens? Token 4 may see tokens 1 to 4, but not token 5. A mask that only works for one new token at a time will fail here. One test checks exactly this.
