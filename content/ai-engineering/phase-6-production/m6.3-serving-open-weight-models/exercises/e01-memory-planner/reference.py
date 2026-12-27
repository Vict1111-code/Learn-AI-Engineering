BYTES = {"bf16": 2.0, "int8": 1.0, "int4": 0.5}


def weight_gb(params, precision):
    return round(params * BYTES[precision] / 1e9, 2)


def kv_bytes_per_token(layers, kv_heads, head_dim, kv_bytes=2):
    return 2 * layers * kv_heads * head_dim * kv_bytes


def max_sequences(gpu_gb, params, precision, layers, kv_heads, head_dim, context_tokens, usable=0.9):
    free = gpu_gb * 1e9 * usable - params * BYTES[precision]
    if free <= 0:
        return 0
    return int(free // (context_tokens * kv_bytes_per_token(layers, kv_heads, head_dim)))


def min_gpus(gpu_gb, params, precision, layers, kv_heads, head_dim, context_tokens, sequences, usable=0.9):
    for n in (1, 2, 4, 8):
        if max_sequences(gpu_gb * n, params, precision, layers, kv_heads, head_dim, context_tokens, usable) >= sequences:
            return n
    return None
