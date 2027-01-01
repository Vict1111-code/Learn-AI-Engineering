# E05. Pages for the cache

**Scenario.** A chatbot for a telecom company in Lagos runs on one GPU with 24 GB, and 16 GB of it are left for the KV cache after the weights. The first server reserved room for the longest possible reply (4,096 tokens) for every request, so only a handful of users fit, although most chats are short. vLLM does it differently: it gives out the cache in small **blocks** (pages) of, say, 16 tokens, only as a chat grows. You calculate how much memory each way wastes, and how many users fit.

Only the Python standard library is needed.

**Task.**

- `bytes_per_token(layers, kv_heads, head_dim, bytes_per_number=2)`: the cache of one token: keys **and** values, in every layer, for every key-value head.
- `reserved_waste(lengths, max_len)`: every request reserves `max_len` tokens. `lengths` are the tokens actually used. Return the share of the reserved slots that stay empty: `1 − sum(lengths) / (len(lengths) · max_len)`. Raise `ValueError` if a length is above `max_len`, or if there are no requests.
- `blocks_needed(length, block_size)`: the number of blocks for one request: `length / block_size`, rounded **up**. A request of 0 tokens needs 0 blocks. Raise `ValueError` for `block_size < 1`.
- `paged_waste(lengths, block_size)`: the share of the slots in all given-out blocks that stay empty. Return `0.0` if no block was given out.
- `users_that_fit(free_bytes, per_token, length, block_size=None)`: how many requests of `length` tokens fit into `free_bytes`. With `block_size=None`, each request takes exactly `length` tokens of room. Otherwise it takes its blocks, whole. Whole requests only.

**Why this is a piece of the project.** In the project you report how much memory your cache needs. Give it per token, and for the longest context you allow.

**What if** the blocks are very large, say 512 tokens? The waste creeps back: a reply of 20 tokens still takes a whole block. If they are very small, say 1 token, nothing is wasted, but the server spends its time looking up where each token lives. vLLM uses 16 by default, a compromise.
