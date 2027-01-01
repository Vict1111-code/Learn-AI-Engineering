import numpy as np

from solution import dequantize_rows, memory_report, output_error, quantize_rows


def layer(seed=0, rows=64, cols=256):
    rng = np.random.default_rng(seed)
    return rng.normal(0, 0.02, size=(rows, cols)).astype(np.float32)


def test_shapes_types_and_range():
    q, s = quantize_rows(layer())
    assert q.dtype == np.int8 and q.shape == (64, 256)
    assert s.dtype == np.float32 and s.shape == (64,)
    assert int(np.abs(q).max()) == 127
    assert all(int(np.abs(row).max()) == 127 for row in q)      # every row uses its full range


def test_a_small_example_by_hand():
    w = np.array([[0.5, -1.0, 0.25], [0.0, 0.0, 0.0], [2.54, 0.02, -0.01]], dtype=np.float32)
    q, s = quantize_rows(w)
    assert q.tolist() == [[64, -127, 32], [0, 0, 0], [127, 1, 0]]   # 63.5 rounds to the even 64
    assert np.allclose(s, [1 / 127, 1.0, 0.02])
    back = dequantize_rows(q, s)
    assert back.dtype == np.float32
    assert np.abs(back - w).max() <= s.max() / 2 + 1e-6


def test_round_trip_error_is_at_most_half_a_step():
    w = layer(1)
    q, s = quantize_rows(w)
    err = np.abs(dequantize_rows(q, s) - w)
    assert bool((err <= s[:, None] / 2 + 1e-7).all())


def test_memory():
    assert memory_report(layer()) == {"float32": 65536, "float16": 32768, "int8": 16640}


def test_output_error_is_small():
    w = layer(2)
    x = np.random.default_rng(3).normal(size=256).astype(np.float32)
    e = output_error(w, x)
    assert isinstance(e, float) and 0 < e < 0.01


def test_one_outlier_row_does_not_hurt_the_others():
    w = layer(4)
    w[0, 0] = 5.0                                   # an outlier 250 times the usual size
    q, s = quantize_rows(w)
    back = dequantize_rows(q, s)
    rows_ok = np.abs(back[1:] - w[1:]).max()
    assert rows_ok < 0.001                          # one scale for the whole matrix would give ~0.02
    assert int(np.count_nonzero(q[1:])) > 0.9 * q[1:].size
