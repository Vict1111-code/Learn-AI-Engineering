import math

import numpy as np
import pytest
from solution import OrdinalEncoder

ORDER = ["poor", "fair", "good"]


def test_codes_follow_the_given_order_not_the_alphabet():
    enc = OrdinalEncoder(ORDER).fit(["good", "poor", "fair"])
    assert enc.transform(["good", "poor", "fair"]).tolist() == [2.0, 0.0, 1.0]
    assert enc.transform(["fair", "good", "poor"]).tolist() == [1.0, 2.0, 0.0]


def test_text_is_cleaned_before_it_is_looked_up():
    enc = OrdinalEncoder(["Primary", "Secondary", "Tertiary"]).fit(["primary"])
    assert enc.transform([" TERTIARY ", "Secondary", "primary"]).tolist() == [2.0, 1.0, 0.0]


def test_unknown_and_missing_values_in_production():
    enc = OrdinalEncoder(ORDER, unknown=-1).fit(ORDER)
    out = enc.transform(["excellent", None, float("nan"), "good"])
    assert out[0] == -1.0 and math.isnan(out[1]) and math.isnan(out[2]) and out[3] == 2.0
    assert out.dtype == float


def test_fit_refuses_training_values_missing_from_the_order():
    enc = OrdinalEncoder(ORDER)
    with pytest.raises(ValueError) as e:
        enc.fit(["good", "poor", "fiar", None])
    assert "fiar" in str(e.value)
    enc.fit(["good", None])                  # a missing value is not a typo


def test_a_bad_order_is_refused():
    for bad in ([], ["a", "A "], ["a", None]):
        with pytest.raises(ValueError):
            OrdinalEncoder(bad)


def test_transform_before_fit_and_inverse():
    enc = OrdinalEncoder(ORDER)
    with pytest.raises(RuntimeError):
        enc.transform(["good"])
    enc.fit(ORDER)
    assert enc.inverse([2, 0.0, -1, float("nan"), 1.5]) == ["good", "poor", "(unknown)", None, "(unknown)"]
