import pytest
from solution import join_audit, safe_left_join

LEFT = [{"id": "C1", "plan": "daily", "city": "Lusaka"}, {"id": "C2", "plan": "weekly", "city": "Ndola"},
        {"id": "C3", "plan": "daily", "city": "Kitwe"}, {"id": "C4", "plan": "monthly", "city": "Lusaka"},
        {"id": "C5", "plan": "weekly", "city": "Kabwe"}]
RIGHT = [{"id": "C1", "plan": "D-100", "city": "LUN"}, {"id": "C2", "plan": "W-200", "city": "NDO"},
         {"id": "C6", "plan": "D-100", "city": "LUN"}, {"id": "C7", "plan": "M-500", "city": "KIT"},
         {"id": "C8", "plan": "W-200", "city": "LUN"}]


def test_audit_of_a_clean_join():
    a = join_audit(LEFT, RIGHT, "id")
    assert a == {"left_rows": 5, "right_rows": 5, "matched_keys": 2, "left_only": ["C3", "C4", "C5"],
                 "right_only": ["C6", "C7", "C8"], "duplicate_right_keys": [], "rows_after_inner": 2,
                 "rows_after_left": 5}


def test_audit_shows_the_join_that_multiplies_rows():
    right = RIGHT + [{"id": "C2", "plan": "W-250", "city": "NDO"}, {"id": "C2", "plan": "W-300", "city": "NDO"}]
    a = join_audit(LEFT, right, "id")
    assert a["duplicate_right_keys"] == ["C2"]
    assert a["rows_after_inner"] == 4 and a["rows_after_left"] == 7      # 5 customers became 7 rows


def test_left_join_keeps_every_left_row_in_order_with_suffixes():
    out = safe_left_join(LEFT, RIGHT, "id")
    assert [r["id"] for r in out] == ["C1", "C2", "C3", "C4", "C5"]
    assert out[0] == {"id": "C1", "plan_left": "daily", "city_left": "Lusaka", "plan_right": "D-100", "city_right": "LUN"}
    assert out[2] == {"id": "C3", "plan_left": "daily", "city_left": "Kitwe", "plan_right": None, "city_right": None}


def test_columns_only_on_one_side_keep_their_names():
    left = [{"meter": "M1", "region": "Kano"}, {"meter": "M2", "region": "Jos"}]
    right = [{"meter": "M1", "tariff": "B"}]
    assert safe_left_join(left, right, "meter", suffixes=("_a", "_b")) == [
        {"meter": "M1", "region": "Kano", "tariff": "B"}, {"meter": "M2", "region": "Jos", "tariff": None}]


def test_duplicate_keys_on_the_right_are_refused_and_named():
    right = RIGHT + [{"id": "C7", "plan": "x", "city": "y"}, {"id": "C1", "plan": "x", "city": "y"}]
    with pytest.raises(ValueError) as e:
        safe_left_join(LEFT, right, "id")
    assert "'C1'" in str(e.value) and "'C7'" in str(e.value)


def test_inputs_are_not_changed():
    left = [dict(r) for r in LEFT]
    safe_left_join(left, RIGHT, "id")
    join_audit(left, RIGHT, "id")
    assert left == LEFT
