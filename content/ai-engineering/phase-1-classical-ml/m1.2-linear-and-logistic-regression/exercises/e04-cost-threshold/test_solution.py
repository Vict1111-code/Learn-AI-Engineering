import numpy as np
from solution import expected_cost, best_threshold

y = np.array([0, 0, 1, 1])
p = np.array([0.1, 0.4, 0.35, 0.8])


def test_expected_cost_known():
    assert expected_cost(y, p, 0.5, 1, 10) == 10.0   # misses the 0.35 positive
    assert expected_cost(y, p, 0.35, 1, 10) == 1.0   # flags 0.4 wrongly
    assert expected_cost(y, p, 0.0, 1, 10) == 2.0    # flags everyone


def test_equal_costs_tie_takes_smallest_threshold():
    assert best_threshold(y, p, 1, 1) == (0.35, 1.0)


def test_expensive_false_positives_raise_threshold():
    assert best_threshold(y, p, 10, 1) == (0.8, 1.0)


def test_nobody_flagged_is_sometimes_best():
    t, c = best_threshold(np.array([0, 0, 0]), np.array([0.2, 0.5, 0.9]), 1, 5)
    assert t == np.inf and c == 0.0


def test_returns_python_floats():
    t, c = best_threshold(y, p, 1, 10)
    assert type(t) is float and type(c) is float


def test_expensive_misses_lower_the_threshold():
    t_cheap, _ = best_threshold(y, p, 1, 1)
    t_dear, _ = best_threshold(y, p, 1, 100)
    assert t_dear <= t_cheap
