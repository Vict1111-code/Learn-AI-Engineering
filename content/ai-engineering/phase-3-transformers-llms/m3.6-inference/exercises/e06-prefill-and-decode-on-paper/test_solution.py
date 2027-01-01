import pytest
from solution import bound, crossover_batch, decode_step_seconds, prefill_seconds, request_seconds

# An invented GPU, round numbers close to a large data-centre card of 2021.
GPU = {"flops": 300e12, "bandwidth": 2e12}
N = 7e9


def test_prefill():
    assert prefill_seconds(N, 1000, GPU) == pytest.approx(2 * 7e9 * 1000 / 150e12)
    assert prefill_seconds(N, 1000, GPU, mfu=1.0) == pytest.approx(prefill_seconds(N, 1000, GPU) / 2)


def test_decode_alone_is_reading_the_weights():
    assert decode_step_seconds(N, 2, GPU) == pytest.approx(7e9 * 2 / 2e12)
    assert bound(N, 2, GPU) == "memory"


def test_a_big_batch_costs_arithmetic():
    assert decode_step_seconds(N, 2, GPU, batch=512) == pytest.approx(2 * 7e9 * 512 / 150e12)
    assert bound(N, 2, GPU, batch=512) == "compute"


def test_batch_is_nearly_free_until_the_crossover():
    assert decode_step_seconds(N, 2, GPU, batch=32) == decode_step_seconds(N, 2, GPU, batch=1)
    assert crossover_batch(2, GPU) == 75
    assert bound(N, 2, GPU, batch=75) == "compute" and bound(N, 2, GPU, batch=74) == "memory"


def test_the_crossover_does_not_depend_on_the_model():
    for params in [1e8, 7e9, 7e10]:
        b = crossover_batch(2, GPU)
        assert bound(params, 2, GPU, batch=b) == "compute" and bound(params, 2, GPU, batch=b - 1) == "memory"


def test_one_request():
    ttft, total = request_seconds(N, 2, GPU, prompt_tokens=1000, output_tokens=200)
    assert ttft == pytest.approx(14e12 / 150e12 + 0.007)
    assert total == pytest.approx(14e12 / 150e12 + 200 * 0.007)
    assert total / 200 > ttft / 20, "writing 200 tokens takes far longer than reading 1000"


def test_quantizing_helps_decode_not_prefill():
    slow = request_seconds(N, 2, GPU, 1000, 200)
    fast = request_seconds(N, 1, GPU, 1000, 200)
    assert fast[1] < 0.6 * slow[1]
    assert fast[0] - decode_step_seconds(N, 1, GPU) == pytest.approx(slow[0] - decode_step_seconds(N, 2, GPU)), "the prefill is the same"
    assert crossover_batch(1, GPU) == 38
