from solution import kv_bytes_per_token, max_sequences, min_gpus, weight_gb

L8B = dict(layers=32, kv_heads=8, head_dim=128)
L70B = dict(layers=80, kv_heads=8, head_dim=128)


def test_weights():
    assert weight_gb(8e9, "bf16") == 16.0
    assert weight_gb(8e9, "int4") == 4.0
    assert weight_gb(70.6e9, "int8") == 70.6


def test_kv_cache():
    assert kv_bytes_per_token(**L8B) == 131072            # 128 KiB per token
    assert kv_bytes_per_token(**L70B) == 327680
    assert kv_bytes_per_token(32, 32, 128) == 4 * 131072  # full multi-head attention
    assert kv_bytes_per_token(32, 8, 128, kv_bytes=1) == 65536


def test_max_sequences():
    assert max_sequences(24, 8e9, "bf16", context_tokens=4096, **L8B) == 10
    assert max_sequences(24, 8e9, "int4", context_tokens=4096, **L8B) == 32
    assert max_sequences(80, 8e9, "bf16", context_tokens=2048, **L8B) == 208
    assert max_sequences(24, 70.6e9, "int4", context_tokens=2048, **L70B) == 0


def test_min_gpus():
    assert min_gpus(80, 70.6e9, "bf16", context_tokens=4096, sequences=32, **L70B) == 4
    assert min_gpus(80, 70.6e9, "int4", context_tokens=4096, sequences=16, **L70B) == 1
    assert min_gpus(24, 8e9, "bf16", context_tokens=4096, sequences=10, **L8B) == 1
    assert min_gpus(24, 8e9, "bf16", context_tokens=4096, sequences=11, **L8B) == 2
    assert min_gpus(24, 70.6e9, "bf16", context_tokens=4096, sequences=1000, **L70B) is None
