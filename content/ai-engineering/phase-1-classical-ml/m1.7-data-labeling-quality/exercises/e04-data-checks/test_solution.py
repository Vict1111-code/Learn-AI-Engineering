import pytest
from solution import check_rows, duplicates_across, median_shift

RULES = {
    "price": {"type": (int, float), "min": 1, "max": 100000},
    "city": {"type": str, "allowed": {"Lagos", "Kano"}},
    "note": {"type": str, "required": False},
}


def test_clean_rows_have_no_problems():
    assert check_rows([{"price": 5, "city": "Lagos", "note": "ok"}, {"price": 2.5, "city": "Kano"}], RULES) == []
    assert check_rows([], RULES) == []


def test_each_problem_is_named_and_ordered():
    rows = [{"price": None, "city": "Lagos"}, {"price": "12", "city": "Accra"}, {"price": 0, "city": 7}, {"city": "Kano", "note": 3}]
    assert check_rows(rows, RULES) == [
        (0, "price", "missing"), (1, "price", "type"), (1, "city", "allowed"),
        (2, "price", "range"), (2, "city", "type"), (3, "price", "missing"), (3, "note", "type")]


def test_nan_is_missing_and_optional_gaps_are_fine():
    assert check_rows([{"price": float("nan"), "city": "Lagos", "note": None}], RULES) == [(0, "price", "missing")]


def test_booleans_are_not_numbers():
    assert check_rows([{"price": True, "city": "Lagos"}], RULES) == [(0, "price", "type")]
    assert check_rows([{"f": True}, {"f": 1}], {"f": {"type": bool}}) == [(1, "f", "type")]


def test_limits_are_inclusive():
    rows = [{"price": p, "city": "Lagos"} for p in (1, 100000, 100001)]
    assert check_rows(rows, RULES) == [(2, "price", "range")]


def test_duplicates_ignore_case_and_spaces_but_need_every_key():
    train = [{"text": "Hello there ", "user": 1}, {"text": "bye", "user": 2}]
    test = [{"text": "new", "user": 1}, {"text": " hello THERE", "user": 1}, {"text": "bye", "user": 9}]
    assert duplicates_across(train, test, ["text", "user"]) == [1]
    assert duplicates_across(train, test, ["text"]) == [1, 2]


def test_median_shift_catches_a_unit_change_both_ways_but_not_an_outlier():
    naira = [1200, 850, 430, 990, 1500]
    kobo = [p * 100 for p in naira]
    assert median_shift(naira, kobo) and median_shift(kobo, naira)
    assert not median_shift(naira, naira[:-1] + [9_000_000])
    assert not median_shift([10], [20]) and median_shift([10], [21])


def test_median_shift_refuses_what_it_cannot_compare():
    for old, new in (([], [1]), ([1], []), ([0, 0], [1]), ([1], [-5])):
        with pytest.raises(ValueError):
            median_shift(old, new)
