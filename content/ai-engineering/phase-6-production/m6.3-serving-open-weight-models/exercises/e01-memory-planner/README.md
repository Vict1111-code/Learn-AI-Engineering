# E01. Will it fit? Weights and the KV cache

**Scenario.** Your team wants to serve an 8-billion-parameter model on one 24 GB GPU. Someone says "8 billion times 2 bytes is 16 GB, so it fits". It does, and then it runs out of memory under load, because every sequence being generated also needs memory for its **KV cache**. You write the calculator that answers "how many conversations can this GPU hold at once?".

Only the Python standard library is needed.

**Task.** In `solution.py`. Use 1 GB = 10^9 bytes.

- `BYTES = {"bf16": 2.0, "int8": 1.0, "int4": 0.5}`: bytes per parameter (define this constant).
- `weight_gb(params, precision)`: memory for the weights in GB, rounded to 2 places.
- `kv_bytes_per_token(layers, kv_heads, head_dim, kv_bytes=2)`: every layer stores a key and a value vector of `kv_heads * head_dim` numbers per token, so `2 * layers * kv_heads * head_dim * kv_bytes`.
- `max_sequences(gpu_gb, params, precision, layers, kv_heads, head_dim, context_tokens, usable=0.9)`: the number of sequences of `context_tokens` tokens whose KV cache fits in `gpu_gb * usable` after the weights. `0` if the weights alone do not fit. Round down.
- `min_gpus(gpu_gb, params, precision, layers, kv_heads, head_dim, context_tokens, sequences, usable=0.9)`: the smallest number of GPUs, from 1, 2, 4 or 8, whose combined memory holds the weights and `sequences` sequences; `None` if even 8 are not enough.

**What if** a model used full multi-head attention (as many KV heads as attention heads, say 32 instead of 8)? Its KV cache would be four times larger, and the same GPU would hold a quarter as many conversations. That is why most recent open models use grouped-query attention.
