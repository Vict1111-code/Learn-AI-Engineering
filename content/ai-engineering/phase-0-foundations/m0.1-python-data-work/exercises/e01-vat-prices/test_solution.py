import numpy as np
from solution import add_vat


def test_adds_vat_and_rounds():
    out = add_vat(np.array([1000.0, 200.0]))
    assert out.tolist() == [1075.0, 215.0]


def test_keeps_nan():
    out = add_vat(np.array([100.0, np.nan]))
    assert out[0] == 108.0 and np.isnan(out[1])


def test_does_not_mutate_input():
    a = np.array([100.0, 200.0])
    add_vat(a)
    assert a.tolist() == [100.0, 200.0]


def test_custom_rate():
    assert add_vat(np.array([100.0]), rate=0.1).tolist() == [110.0]


def test_accepts_integer_input():
    assert add_vat(np.array([100, 200])).tolist() == [108.0, 215.0]
