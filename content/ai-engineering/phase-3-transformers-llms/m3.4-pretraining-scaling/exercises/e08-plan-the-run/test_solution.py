import math

import pytest
from solution import budget_flops, chinchilla_plan, cost, days, gpu_hours_for, plan_sheet, tokens_per_param

H100 = 989e12


def test_budget_flops():
    assert budget_flops(84.26, H100, 0.4) == pytest.approx(1.2e20, rel=1e-3)
    with pytest.raises(ValueError):
        budget_flops(10, H100, 0)
    with pytest.raises(ValueError):
        budget_flops(10, H100, 1.5)


def test_chinchilla_plan():
    n, tokens = chinchilla_plan(1.2e20)
    assert n == pytest.approx(1e9) and tokens == pytest.approx(2e10)
    n, tokens = chinchilla_plan(1.2e20, tokens_per_param=80)
    assert n == pytest.approx(5e8) and tokens / n == pytest.approx(80)


def test_example_one_of_the_module():
    assert gpu_hours_for(1e9, 2e10, H100, 0.4) == pytest.approx(84.26, abs=0.01)
    assert gpu_hours_for(1e9, 2e10, H100, 0.2) == pytest.approx(2 * 84.26, abs=0.02)


def test_days_cost_ratio():
    assert days(2000, 8) == pytest.approx(2000 / 8 / 24)
    assert cost(2000, 2.5) == 5000
    assert tokens_per_param(1e9, 2e10) == 20
    assert tokens_per_param(8e9, 15e12) == pytest.approx(1875)


def test_plan_sheet():
    sheet = plan_sheet(2000, 8, H100, 0.4, 2.5)
    assert set(sheet) == {"flops", "params", "tokens", "days", "cost"}
    assert sheet["flops"] == pytest.approx(2.848e21, rel=1e-3)
    assert sheet["params"] == pytest.approx(4.872e9, rel=1e-3)
    assert sheet["tokens"] == pytest.approx(20 * sheet["params"])
    assert sheet["days"] == pytest.approx(10.4167, abs=1e-3) and sheet["cost"] == 5000


def test_half_the_utilization():
    full = plan_sheet(2000, 8, H100, 0.4, 2.5)["params"]
    half = plan_sheet(2000, 8, H100, 0.2, 2.5)["params"]
    assert half / full == pytest.approx(math.sqrt(0.5))
