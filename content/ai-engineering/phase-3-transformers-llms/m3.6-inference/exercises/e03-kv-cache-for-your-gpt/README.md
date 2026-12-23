# E03. A KV cache for your GPT
**Scenario.** Now the real thing: your GPT from Module 3.3, with rotary positions and several layers. With a cache, every layer keeps its own keys and values, and the new tokens must be turned by the angle of their *real* position, not by the angle of position 0. Get this wrong and the model still writes fluent text. It is just not the text your model would write. So the only acceptable proof is that the outputs are the same as without the cache.

This exercise needs PyTorch and runs on your own computer.

**What is given.** `Config`, `rotate(x, start)` (rotary positions for tokens that begin at position `start`), and `GPT` with the same weights and names as your model from Module 3.3. Its `forward(tokens)` works as before, without a cache.

**Task.**

- `Block.forward_cached(self, x, cache)`: `x` holds the **new** tokens `(b, n, d)`. `cache` is `None` or a tuple `(keys, values)`, each `(b, heads, past, head_dim)`. Turn the new queries and keys with `start = past`, append the new keys and values to the cache, and let the new tokens attend to all stored ones, with a mask that lets new token `i` see positions up to `past + i`. Returns `(output, (keys, values))`.
- `GPT.forward_cached(self, tokens, caches=None)`: `caches` is `None` or a list with one cache per block. Returns `(logits for the new tokens, new caches)`. If the stored tokens plus the new ones are more than `config.context`, raise `ValueError`.
- `generate(model, prompt, n, use_cache=True, temperature=0.0, generator=None)`: `prompt` is a list of token numbers. Returns the list with `n` new tokens. With a cache: one call for the whole prompt (the **prefill**), then one call per new token (the **decode**). Without: the whole text each time. Temperature 0 takes the highest score. Otherwise, divide by the temperature and draw with `torch.multinomial(..., generator=generator)`. Under `torch.no_grad()`.

**What if** you use `is_causal=True` in `scaled_dot_product_attention` while new tokens look at a cache? PyTorch then aligns the mask to the top left corner: the first new token may see only the first *stored* token. With one new token at a time, it then sees only token 0. Nothing crashes. Build the mask yourself.
