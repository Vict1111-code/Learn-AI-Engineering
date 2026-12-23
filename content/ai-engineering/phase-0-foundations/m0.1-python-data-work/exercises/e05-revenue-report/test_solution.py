import pandas as pd
import pytest
from solution import revenue_by_manager


def _sales():
    return pd.DataFrame({
        "branch": ["Otukpo", "otukpo ", "Makurdi", "Lagos"],
        "qty": [2, 1, 3, 1],
        "price": [100.0, 50.0, 10.0, 7.0],
    })


def _branches():
    return pd.DataFrame({"branch": ["OTUKPO", "Makurdi"], "manager": ["Ada", "Tunde"]})


def test_totals_and_order():
    out = revenue_by_manager(_sales(), _branches())
    assert list(out.columns) == ["manager", "revenue"]
    assert out["manager"].tolist() == ["Ada", "Tunde", "UNASSIGNED"]
    assert out["revenue"].tolist() == [250.0, 30.0, 7.0]
    assert list(out.index) == [0, 1, 2]


def test_total_matches_input():
    s = _sales()
    out = revenue_by_manager(s, _branches())
    assert out["revenue"].sum() == (s["qty"] * s["price"]).sum()


def test_duplicate_branch_raises():
    b = pd.DataFrame({"branch": ["Otukpo", "otukpo"], "manager": ["A", "B"]})
    with pytest.raises(ValueError):
        revenue_by_manager(_sales(), b)


def test_inputs_not_mutated():
    s, b = _sales(), _branches()
    revenue_by_manager(s, b)
    assert list(s.columns) == ["branch", "qty", "price"]
    assert list(b.columns) == ["branch", "manager"]
