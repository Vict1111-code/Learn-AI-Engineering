BYTES = {"bf16": 2.0, "int8": 1.0, "int4": 0.5}


def weight_gb(params, precision):
    raise NotImplementedError


def kv_bytes_per_token(layers, kv_heads, head_dim, kv_bytes=2):
    raise NotImplementedError


def max_sequences(gpu_gb, params, precision, layers, kv_heads, head_dim, context_tokens, usable=0.9):
    raise NotImplementedError


def min_gpus(gpu_gb, params, precision, layers, kv_heads, head_dim, context_tokens, sequences, usable=0.9):
    raise NotImplementedError
