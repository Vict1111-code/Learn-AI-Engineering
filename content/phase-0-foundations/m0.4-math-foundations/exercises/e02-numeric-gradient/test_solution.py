import numpy as np
from solution import numeric_grad, grad_check

f = lambda x: float(np.sum(x ** 2) + 3 * x[0])
good = lambda x: 2 * x + np.array([3.0] + [0.0] * (len(x) - 1))
bad = lambda x: 2 * x


def test_numeric_grad_matches_formula():
    x = np.array([1.0, -2.0, 0.5])
    assert np.allclose(numeric_grad(f, x), good(x), atol=1e-6)


def test_grad_check_accepts_correct_gradient():
    assert grad_check(f, good, np.array([1.0, 2.0]))


def test_grad_check_rejects_wrong_gradient():
    assert not grad_check(f, bad, np.array([1.0, 2.0]))


def test_input_not_modified():
    x = np.array([1.0, 2.0])
    numeric_grad(f, x)
    assert x.tolist() == [1.0, 2.0]
