import numpy as np
import pytest
from solution import OneHot


def test_train_columns_in_sorted_order():
    enc = OneHot()
    out = enc.fit_transform(["Lagos", "Abuja", "Abuja", "Kano"])
    assert enc.categories_ == ["Abuja", "Kano", "Lagos"]
    assert out.tolist() == [[0, 0, 1], [1, 0, 0], [1, 0, 0], [0, 1, 0]]
    assert out.dtype == float


def test_a_value_never_seen_in_training_becomes_all_zeros():
    enc = OneHot().fit(["Lagos", "Abuja", "Abuja", "Kano"])
    assert enc.transform(["Lagos", "Abuja", "Enugu", "Kano"]).tolist() == [[0, 0, 1], [1, 0, 0], [0, 0, 0], [0, 1, 0]]


def test_the_test_set_never_adds_columns():
    enc = OneHot().fit(["Lagos", "Kano"])
    assert enc.transform(["Enugu", "Enugu", "Jos"]).shape == (3, 2)
    assert enc.categories_ == ["Kano", "Lagos"]


def test_missing_is_a_category_of_its_own_and_numbers_become_text():
    enc = OneHot().fit(["a", None, 3, "a"])
    assert enc.categories_ == ["(missing)", "3", "a"]
    assert enc.transform([None, 3, "3"]).tolist() == [[1, 0, 0], [0, 1, 0], [0, 1, 0]]


def test_rare_values_are_treated_like_unknown_ones():
    enc = OneHot(min_count=2).fit(["ikeja", "ikeja", "yaba", "lekki", "lekki", "lekki"])
    assert enc.categories_ == ["ikeja", "lekki"]
    assert enc.transform(["yaba"]).tolist() == [[0, 0]]
    with pytest.raises(ValueError):
        OneHot(min_count=0)


def test_names_and_errors_before_fit():
    enc = OneHot()
    with pytest.raises(RuntimeError):
        enc.transform(["x"])
    with pytest.raises(RuntimeError):
        enc.feature_names("city")
    enc.fit(["Kano", "Abuja"])
    assert enc.feature_names("city") == ["city=Abuja", "city=Kano"]
