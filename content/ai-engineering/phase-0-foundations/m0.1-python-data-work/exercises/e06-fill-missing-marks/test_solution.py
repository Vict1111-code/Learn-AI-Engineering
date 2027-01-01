import numpy as np
import pytest
from solution import add_report_column, count_still_missing

NAN = np.nan


def register():
    return np.array([[12.0, 14.0], [NAN, 11.0], [17.0, NAN], [NAN, NAN], [0.0, 13.0]])


def test_shape_and_original_columns_kept():
    out = add_report_column(register())
    assert out.shape == (5, 3)
    np.testing.assert_array_equal(out[:, :2], register())


def test_third_column_follows_the_rule():
    out = add_report_column(register())
    np.testing.assert_array_equal(out[:, 2], [12.0, 11.0, 17.0, NAN, 0.0])


def test_a_zero_is_a_real_mark():
    out = add_report_column(np.array([[0.0, 9.0]]))
    assert out[0, 2] == 0.0


def test_input_is_not_changed():
    m = register()
    before = m.copy()
    add_report_column(m)
    np.testing.assert_array_equal(m, before)


def test_count_still_missing():
    assert count_still_missing(register()) == 1
    assert isinstance(count_still_missing(register()), int)
    assert count_still_missing(np.array([[1.0, 2.0]])) == 0


def test_wrong_shapes_are_refused():
    with pytest.raises(ValueError):
        add_report_column(np.array([1.0, 2.0]))
    with pytest.raises(ValueError):
        add_report_column(np.ones((4, 3)))


def test_a_whole_school():
    rng = np.random.default_rng(7)
    m = np.round(rng.uniform(0, 20, size=(1400, 2)))
    m[rng.random(1400) < 0.2, 0] = NAN
    out = add_report_column(m)
    gaps = np.isnan(m[:, 0])
    np.testing.assert_array_equal(out[gaps, 2], m[gaps, 1])
    np.testing.assert_array_equal(out[~gaps, 2], m[~gaps, 0])
