import pytest
from solution import percentile, route_summary, slo

FAQ = [{"route": "faq", "latency_ms": 1000 + 100 * i, "ok": True} for i in range(20)]
REFUND = [{"route": "refund", "latency_ms": 2000 + 200 * i, "ok": i != 7} for i in range(19)] + [
    {"route": "refund", "latency_ms": 20000, "ok": False}]


def test_percentile_nearest_rank():
    assert percentile([5, 1, 4, 2, 3], 50) == 3
    assert percentile(list(range(1, 101)), 95) == 95
    assert percentile([7, 3], 0) == 3
    assert percentile([7, 3], 100) == 7
    with pytest.raises(ValueError):
        percentile([], 50)


def test_route_summary():
    s = route_summary(FAQ + REFUND)
    assert s["faq"] == {"n": 20, "p50": 1900, "p95": 2800, "p99": 2900, "error_rate": 0.0}
    assert s["refund"] == {"n": 20, "p50": 3800, "p95": 5600, "p99": 20000, "error_rate": 0.1}


def test_slo():
    assert slo(FAQ + REFUND, 6000, 0.95) == {"good_ratio": 0.95, "met": True, "budget_used": 1.0}
    assert slo(FAQ + REFUND, 3000, 0.95) == {"good_ratio": 0.65, "met": False, "budget_used": 7.0}
