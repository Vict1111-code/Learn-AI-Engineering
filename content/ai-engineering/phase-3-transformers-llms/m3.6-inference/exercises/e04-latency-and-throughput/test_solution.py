import pytest
from solution import best_batch, max_batch_by_memory, percentile, step_ms, summarize, tokens_per_second


def test_percentile():
    assert percentile([3, 1, 2], 50) == 2 and percentile([1, 2, 3, 4], 50) == 2.5
    assert percentile([10, 20], 95) == pytest.approx(19.5) and percentile([7], 99) == 7
    assert percentile(list(range(101)), 95) == 95
    with pytest.raises(ValueError):
        percentile([], 50)


def test_summarize():
    requests = [dict(sent=0.0, first_token=0.2, done=2.2, output_tokens=21),
                dict(sent=0.5, first_token=0.9, done=1.9, output_tokens=11),
                dict(sent=1.0, first_token=4.0, done=4.0, output_tokens=1)]
    s = summarize(requests)
    assert s["ttft_p50"] == pytest.approx(0.4) and s["ttft_p95"] == pytest.approx(2.74)
    assert s["tpot_mean"] == pytest.approx(0.1) and s["throughput"] == pytest.approx(33 / 4.0)


def test_the_mean_hides_the_slow_request():
    requests = [dict(sent=0, first_token=0.1, done=1, output_tokens=10) for _ in range(99)]
    requests.append(dict(sent=0, first_token=30, done=31, output_tokens=10))
    s = summarize(requests)
    mean = sum(r["first_token"] - r["sent"] for r in requests) / 100
    assert mean < 0.5 and s["ttft_p50"] == pytest.approx(0.1) and s["ttft_p95"] == pytest.approx(0.1)
    assert percentile([r["first_token"] for r in requests], 99.5) > 10


def test_batching():
    assert step_ms(1, 20, 0.5) == 20.5 and step_ms(32, 20, 0.5) == 36
    one, many = tokens_per_second(1, 20, 0.5), tokens_per_second(32, 20, 0.5)
    assert one == pytest.approx(48.78, abs=0.01) and many == pytest.approx(888.9, abs=0.1)
    assert many / one > 18 and step_ms(32, 20, 0.5) / step_ms(1, 20, 0.5) < 1.8


def test_best_batch():
    assert best_batch(20, 0.5, 36, 64) == 32 and best_batch(20, 0.5, 100, 64) == 64
    assert best_batch(20, 0.5, 20.4, 64) == 0 and best_batch(20, 0.5, 20.5, 64) == 1


def test_max_batch_by_memory():
    gib = 2 ** 30
    assert max_batch_by_memory(80 * gib, 16 * gib, 131_072, 8192) == 56
    assert max_batch_by_memory(80 * gib, 16 * gib, 131_072, 8192, reserve=0) == 64
    assert max_batch_by_memory(16 * gib, 16 * gib, 131_072, 8192) == 0
    assert isinstance(max_batch_by_memory(80 * gib, 16 * gib, 131_072, 2048), int)
