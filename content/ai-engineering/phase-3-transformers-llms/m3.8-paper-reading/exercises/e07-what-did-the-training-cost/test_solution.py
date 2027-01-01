import pytest
from solution import cost, days, gpu_hours, implied_mfu, plausible

A100_BF16 = 312e12        # peak FLOPs per second of an A100 in bf16, from its data sheet
A100_FP32 = 19.5e12       # and in plain fp32, without tensor cores
GPT3 = 3.14e23            # GPT-3's training compute, from its paper


def test_gpu_hours():
    assert gpu_hours(3600 * 100e12, 100e12, 1.0) == pytest.approx(1.0)
    assert gpu_hours(GPT3, A100_BF16, 0.4) == pytest.approx(GPT3 / (A100_BF16 * 0.4) / 3600)
    for mfu in [0, 1.5]:
        with pytest.raises(ValueError):
            gpu_hours(1e20, A100_BF16, mfu)


def test_days_on_a_cluster():
    d = days(GPT3, 1024, A100_BF16, 0.4)
    assert d == pytest.approx(28.4, abs=0.1), "GPT-3 on 1,024 A100s at 40 % would take about four weeks"


def test_the_report_is_plausible():
    mfu = implied_mfu(7e9, 2e12, 512, 21, A100_BF16)
    assert mfu == pytest.approx(0.29, abs=0.005)
    assert plausible(7e9, 2e12, 512, 21, A100_BF16)


def test_too_good_to_be_true():
    assert implied_mfu(7e9, 2e12, 512, 7, A100_BF16) > 0.8
    assert not plausible(7e9, 2e12, 512, 7, A100_BF16)
    assert not plausible(7e9, 2e12, 512, 21, A100_FP32), "impossible in fp32: the peak assumed matters"


def test_edges_count_as_plausible():
    mfu = implied_mfu(7e9, 2e12, 512, 21, A100_BF16)
    assert plausible(7e9, 2e12, 512, 21, A100_BF16, low=mfu, high=mfu)


def test_cost():
    flops = 6 * 7e9 * 2e12
    assert cost(flops, A100_BF16, 0.4, 2.0) == pytest.approx(gpu_hours(flops, A100_BF16, 0.4) * 2.0)
    assert 100_000 < cost(flops, A100_BF16, 0.4, 2.0) < 500_000
