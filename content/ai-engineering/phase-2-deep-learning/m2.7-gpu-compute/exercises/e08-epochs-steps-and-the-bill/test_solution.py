import pytest
from solution import batches_per_epoch, bottleneck, optimizer_steps, plan_cost


def test_batches_on_paper():
    assert batches_per_epoch(1000, 64) == 16
    assert batches_per_epoch(1000, 64, drop_last=True) == 15
    assert batches_per_epoch(1024, 64) == batches_per_epoch(1024, 64, drop_last=True) == 16
    assert batches_per_epoch(10, 64) == 1 and batches_per_epoch(10, 64, drop_last=True) == 0


def test_steps_with_accumulation():
    assert optimizer_steps(1000, 64, 1) == 16
    assert optimizer_steps(1000, 64, 1, accumulate=4) == 4
    assert optimizer_steps(1000, 64, 3, accumulate=5) == 12          # 16 batches: groups of 5, 5, 5, 1
    assert optimizer_steps(1000, 64, 2, accumulate=4, drop_last=True) == 8


def test_the_quote():
    hours, price = plan_cost(1_200_000, 256, 5, 0.12, 2.5)
    assert hours == pytest.approx(5 * 4688 * 0.12 / 3600)
    assert price == pytest.approx(hours * 2.5)


def test_accumulation_does_not_change_the_time():
    assert plan_cost(1000, 64, 2, 1.0, 1.0) == pytest.approx((32 / 3600, 32 / 3600))


def test_the_bottleneck():
    name, share = bottleneck({"load": 0.6, "forward": 0.15, "backward": 0.2, "step": 0.05})
    assert name == "load" and share == pytest.approx(0.6)
    assert bottleneck({"forward": 1.0, "backward": 1.0}) == ("forward", 0.5)
