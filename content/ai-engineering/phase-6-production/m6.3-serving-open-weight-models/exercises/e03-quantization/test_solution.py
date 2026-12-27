from solution import dequantize, max_error, quantize, quantize_groups


def test_quantize_8bit():
    ints, scale = quantize([0.5, -1.27, 0.0, 1.0], 8)
    assert scale == 0.01
    assert ints == [50, -127, 0, 100]
    assert dequantize(ints, scale) == [0.5, -1.27, 0.0, 1.0]


def test_quantize_4bit_and_zero():
    ints, scale = quantize([0.7, -0.2, 0.1, 0.0], 4)
    assert ints == [7, -2, 1, 0]
    assert abs(scale - 0.1) < 1e-12
    assert quantize([0.0, 0.0], 4) == ([0, 0], 1.0)


def test_error_shrinks_with_bits():
    w = [((i * 37) % 101 - 50) / 100 for i in range(64)]
    e8 = max_error(w, dequantize(*quantize(w, 8)))
    e4 = max_error(w, dequantize(*quantize(w, 4)))
    assert e8 < 0.002 < 0.03 < e4 < 0.04


def test_groups_tame_an_outlier():
    w = [0.01 * ((i % 7) - 3) for i in range(32)]
    w[5] = 2.5                                   # one outlier
    whole = dequantize(*quantize(w, 4))
    grouped = quantize_groups(w, 4, 8)
    assert sum(1 for v in whole if v == 0) >= 30            # almost everything rounds to zero
    assert max_error(w, grouped) == max_error(w[:8], grouped[:8])   # the outlier only hurts its own group
    assert max_error(w[8:], grouped[8:]) < 0.003


def test_last_group_shorter():
    assert len(quantize_groups([1.0, 2.0, 3.0, 4.0, 5.0], 8, 2)) == 5
