import numpy as np
import pytest
from solution import bernoulli_mle, gaussian_mle, fit_line


def test_bernoulli():
    assert bernoulli_mle([1, 0, 1, 1]) == 0.75
    with pytest.raises(ValueError):
        bernoulli_mle([])


def test_gaussian_mle_uses_n():
    m, s = gaussian_mle(np.array([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]))
    assert m == 5.0 and s == pytest.approx(2.0)


def test_fit_line_recovers_parameters():
    rng = np.random.default_rng(0)
    x = rng.uniform(1, 50, 200)
    y = 120.0 * x + 800.0 + rng.normal(0, 1.0, 200)
    w, b = fit_line(x, y)
    assert w == pytest.approx(120.0, rel=0.01)
    assert b == pytest.approx(800.0, rel=0.05)


def test_fit_line_perfect_data():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    w, b = fit_line(x, 2 * x + 1)
    assert w == pytest.approx(2.0, abs=1e-3) and b == pytest.approx(1.0, abs=1e-3)
