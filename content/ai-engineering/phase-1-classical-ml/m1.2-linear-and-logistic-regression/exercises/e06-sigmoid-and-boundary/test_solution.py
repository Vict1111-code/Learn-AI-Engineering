import warnings

import numpy as np
import pytest
from solution import boundary_1d, boundary_x2, predict_class, predict_probability

COEFS = [0.8, -4.0]                              # pass chance from hours studied


def test_probability_values():
    p = predict_probability(COEFS, [0, 5, 10])
    assert p == pytest.approx([1 / (1 + np.exp(4)), 0.5, 1 / (1 + np.exp(-4))])


def test_probability_is_stable_at_the_extremes():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        p = predict_probability([1.0, 0.0], [-1000, 1000])
    assert p[0] == pytest.approx(0.0) and p[1] == pytest.approx(1.0)
    assert np.all((p >= 0) & (p <= 1))


def test_class_at_and_around_the_threshold():
    assert predict_class(COEFS, [4.9, 5.0, 5.1]).tolist() == [0, 1, 1]
    assert predict_class(COEFS, [4.0], threshold=0.2).tolist() == [1]


def test_boundary_1d_is_where_p_equals_t():
    assert boundary_1d(COEFS) == pytest.approx(5.0)
    for t in (0.2, 0.5, 0.9):
        x = boundary_1d(COEFS, t)
        assert predict_probability(COEFS, [x])[0] == pytest.approx(t)
    assert boundary_1d(COEFS, 0.2) < boundary_1d(COEFS, 0.5) < boundary_1d(COEFS, 0.9)
    assert isinstance(boundary_1d(COEFS), float)


def test_negative_coefficient_and_bad_input():
    assert boundary_1d([-2.0, 6.0]) == pytest.approx(3.0)
    with pytest.raises(ValueError):
        boundary_1d([0.0, 1.0])
    with pytest.raises(ValueError):
        boundary_1d(COEFS, 1.0)


def test_boundary_x2_lies_on_the_line():
    w = [-6.0, 0.5, 2.0]
    x1 = np.array([0.0, 4.0, 8.0])
    x2 = boundary_x2(w, x1)
    assert x2 == pytest.approx([3.0, 2.0, 1.0])
    x2t = boundary_x2(w, x1, threshold=0.8)
    z = w[0] + w[1] * x1 + w[2] * x2t
    assert 1 / (1 + np.exp(-z)) == pytest.approx([0.8, 0.8, 0.8])
    with pytest.raises(ValueError):
        boundary_x2([1.0, 1.0, 0.0], x1)
