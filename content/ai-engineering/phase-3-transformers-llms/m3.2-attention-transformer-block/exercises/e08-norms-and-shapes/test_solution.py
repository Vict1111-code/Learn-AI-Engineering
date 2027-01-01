import numpy as np
import pytest
from solution import block_parameters, layer_norm, pre_norm_block, rms_norm, shape_trace

rng = np.random.default_rng(11)


def test_layer_norm_gives_mean_zero_spread_one():
    x = rng.standard_normal((2, 3, 16)) * 5 + 3
    y = layer_norm(x, np.ones(16), np.zeros(16))
    assert np.allclose(y.mean(axis=-1), 0, atol=1e-9)
    assert np.allclose(y.std(axis=-1), 1, atol=1e-3)
    z = layer_norm(x, np.full(16, 2.0), np.full(16, 0.5))
    assert np.allclose(z, 2 * y + 0.5)


def test_layer_norm_by_hand():
    y = layer_norm(np.array([1.0, 2.0, 3.0]), np.ones(3), np.zeros(3), eps=0.0)
    assert y.round(4).tolist() == [-1.2247, 0.0, 1.2247]


def test_rms_norm():
    y = rms_norm(np.array([3.0, 4.0]), np.ones(2), eps=0.0)
    assert y.tolist() == pytest.approx([3 / np.sqrt(12.5), 4 / np.sqrt(12.5)])
    x = rng.standard_normal((4, 8)) + 2
    y = rms_norm(x, np.ones(8))
    assert np.allclose((y ** 2).mean(axis=-1), 1, atol=1e-5)
    assert not np.allclose(y.mean(axis=-1), 0)


def test_pre_norm_block_adds_to_the_stream():
    x = rng.standard_normal((1, 4, 8))
    zero = lambda a: np.zeros_like(a)
    same = lambda a: a
    assert np.array_equal(pre_norm_block(x, zero, zero, same, same), x)
    double = lambda a: 2 * a
    assert np.allclose(pre_norm_block(x, same, same, same, same), 4 * x)
    assert np.allclose(pre_norm_block(x, same, zero, double, same), 3 * x)


def test_shape_trace():
    trace = shape_trace(2, 10, 64, 4, 256)
    assert [name for name, _ in trace] == ["input", "qkv", "heads", "scores", "mixed", "merged", "hidden", "output"]
    assert dict(trace)["heads"] == (2, 4, 10, 16) and dict(trace)["scores"] == (2, 4, 10, 10)
    assert trace[0][1] == trace[-1][1] == (2, 10, 64)
    with pytest.raises(ValueError):
        shape_trace(1, 5, 10, 3, 40)


def test_block_parameters():
    assert block_parameters(768, 3072) == 7_087_872
    assert 12 * block_parameters(768, 3072) == 85_054_464
    assert block_parameters(64, 176, bias=False, norm="rms") == 4 * 64 * 64 + 2 * 64 * 176 + 2 * 64
    with pytest.raises(ValueError):
        block_parameters(64, 256, norm="batch")
