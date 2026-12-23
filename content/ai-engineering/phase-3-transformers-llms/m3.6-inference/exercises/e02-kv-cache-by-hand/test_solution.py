import numpy as np
import pytest
from solution import Cache, attention, kv_cache_bytes, max_tokens, step

rng = np.random.default_rng(0)
d = 8
wq, wk, wv = rng.normal(size=(3, d, d)) / np.sqrt(d)
x = rng.normal(size=(10, d))


def test_attention_is_causal():
    out = attention(x, wq, wk, wv)
    assert out.shape == (10, d)
    changed = x.copy()
    changed[6:] += 1
    assert np.allclose(attention(changed, wq, wk, wv)[:6], out[:6]) and not np.allclose(attention(changed, wq, wk, wv)[6:], out[6:])
    assert np.allclose(out[0], x[0] @ wv)


def test_empty_cache():
    c = Cache(d)
    assert len(c) == 0 and c.keys.shape == (0, d) and c.values.shape == (0, d)


def test_one_token_at_a_time_gives_the_same_answer():
    c, out = Cache(d), []
    for t in range(10):
        out.append(step(x[t:t + 1], c, wq, wk, wv))
    assert len(c) == 10 and np.allclose(np.vstack(out), attention(x, wq, wk, wv))


def test_prefill_then_decode():
    c = Cache(d)
    first = step(x[:6], c, wq, wk, wv)
    rest = [step(x[t:t + 1], c, wq, wk, wv) for t in range(6, 10)]
    assert first.shape == (6, d) and np.allclose(np.vstack([first, *rest]), attention(x, wq, wk, wv))


def test_steps_of_several_tokens():
    c = Cache(d)
    parts = [step(x[a:b], c, wq, wk, wv) for a, b in ((0, 3), (3, 5), (5, 9), (9, 10))]
    assert np.allclose(np.vstack(parts), attention(x, wq, wk, wv))


def test_the_cache_holds_keys_and_values():
    c = Cache(d)
    step(x[:4], c, wq, wk, wv)
    assert np.allclose(c.keys, x[:4] @ wk) and np.allclose(c.values, x[:4] @ wv)


def test_kv_cache_bytes():
    # Llama 3 8B: 32 layers, 8 key-value heads of 128 numbers, bf16.
    assert kv_cache_bytes(32, 8, 128, 1) == 131_072
    assert kv_cache_bytes(32, 8, 128, 8192) == 2 ** 30
    assert kv_cache_bytes(32, 8, 128, 8192, batch=4, bytes_per_number=1) == 2 ** 31
    assert kv_cache_bytes(4, 6, 32, 128) == 2 * 4 * 6 * 32 * 128 * 2


def test_max_tokens():
    assert max_tokens(2 ** 30, 32, 8, 128) == 8192
    assert max_tokens(2 ** 30 - 1, 32, 8, 128) == 8191
    assert max_tokens(20e9, 32, 32, 128) == 38_146
    assert isinstance(max_tokens(1e9, 4, 6, 32), int)
