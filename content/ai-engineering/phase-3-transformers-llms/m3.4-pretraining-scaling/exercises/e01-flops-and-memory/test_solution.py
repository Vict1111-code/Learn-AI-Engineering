import pytest
from solution import attention_flops, compute_optimal, gpu_hours, hidden_size, parameters, training_flops, training_memory_gb


def test_hidden_size():
    assert hidden_size(2048) == 5632 and hidden_size(4096) == 11008 and hidden_size(192, multiple=8) == 512
    assert isinstance(hidden_size(2048), int)


def test_parameters_of_the_module_3_3_model():
    assert parameters(192, 4, 4096) == 2_557_632


def test_parameters_of_one_billion():
    n = parameters(2048, 18, 32000)
    assert 0.9e9 < n < 1.1e9
    assert parameters(2048, 18, 32000, tied=False) - n == 32000 * 2048


def test_training_flops():
    assert training_flops(2_557_632, 8_192_000) == pytest.approx(1.257e14, rel=1e-3)
    assert training_flops(1e9, 2e10) == pytest.approx(1.2e20)


def test_attention_is_small_for_short_texts_but_not_for_long_ones():
    n, tokens = parameters(2048, 18, 32000), 1e9
    short = attention_flops(18, 1024, 2048, tokens) / training_flops(n, tokens)
    long = attention_flops(18, 8192, 2048, tokens) / training_flops(n, tokens)
    assert 0.03 < short < 0.05 and 0.27 < long < 0.31


def test_gpu_hours():
    assert gpu_hours(1.2e20, 989e12, 0.4) == pytest.approx(84.26, rel=1e-3)
    assert gpu_hours(3.6e15, 1e12, 1.0) == pytest.approx(1.0)
    for bad in (0, -0.1, 1.5):
        with pytest.raises(ValueError):
            gpu_hours(1e20, 1e15, bad)


def test_memory():
    assert training_memory_gb(1e9) == pytest.approx(16) and training_memory_gb(7e9) == pytest.approx(112)


def test_compute_optimal():
    n, tokens = compute_optimal(1.2e20)
    assert n == pytest.approx(1e9) and tokens == pytest.approx(2e10)
    n2, tokens2 = compute_optimal(4.8e20)
    assert n2 == pytest.approx(2 * n) and tokens2 == pytest.approx(2 * tokens)
    assert training_flops(*compute_optimal(5.76e23)) == pytest.approx(5.76e23)
