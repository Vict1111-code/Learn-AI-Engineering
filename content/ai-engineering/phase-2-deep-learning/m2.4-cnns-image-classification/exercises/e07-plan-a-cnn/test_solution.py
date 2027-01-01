import pytest
from solution import plan_table, totals

PLAN = [
    {"type": "conv", "out": 16, "k": 3, "s": 1, "p": 1},
    {"type": "pool", "k": 2},
    {"type": "conv", "out": 32, "k": 3, "s": 1, "p": 1},
    {"type": "pool", "k": 2},
    {"type": "conv", "out": 64, "k": 3, "s": 2, "p": 1},
    {"type": "gap"},
    {"type": "linear", "out": 10},
]


def test_shapes():
    rows = plan_table((1, 28, 28), PLAN)
    assert [r["shape"] for r in rows] == [(16, 28, 28), (16, 14, 14), (32, 14, 14), (32, 7, 7),
                                         (64, 4, 4), (64, 1, 1), (10, 1, 1)]


def test_params():
    rows = plan_table((1, 28, 28), PLAN)
    assert [r["params"] for r in rows] == [9 * 16 + 16, 0, 9 * 16 * 32 + 32, 0, 9 * 32 * 64 + 64, 0, 64 * 10 + 10]


def test_receptive_field():
    rows = plan_table((1, 28, 28), PLAN)
    assert [r["field"] for r in rows] == [3, 4, 8, 10, 18, None, None]


def test_flatten_without_gap_is_expensive():
    rows = plan_table((64, 7, 7), [{"type": "linear", "out": 10}])
    assert rows[0]["params"] == 31_370
    rows = plan_table((64, 7, 7), [{"type": "gap"}, {"type": "linear", "out": 10}])
    assert rows[1]["params"] == 650


def test_totals():
    total, largest = totals(plan_table((3, 32, 32), PLAN))
    assert total == (27 * 16 + 16) + (9 * 16 * 32 + 32) + (9 * 32 * 64 + 64) + 650
    assert largest == 16 * 32 * 32


def test_bad_plans():
    with pytest.raises(ValueError):
        plan_table((1, 4, 4), [{"type": "conv", "out": 8, "k": 5, "s": 1, "p": 0}])
    with pytest.raises(ValueError):
        plan_table((1, 8, 8), [{"type": "pool", "k": 2}] * 4)
    with pytest.raises(ValueError):
        plan_table((1, 8, 8), [{"type": "dropout"}])
