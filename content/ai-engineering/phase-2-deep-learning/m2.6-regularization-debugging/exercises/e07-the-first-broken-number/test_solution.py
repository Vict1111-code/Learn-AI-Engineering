import math

import numpy as np
from solution import first_bad, guard, spike

NAN, INF = float("nan"), float("inf")


def test_first_bad_finds_the_birthplace():
    trace = [("embed", np.ones(3)), ("linear1", np.array([1.0, INF])), ("relu", np.array([1.0, INF])),
             ("linear2", np.array([NAN, 2.0])), ("loss", np.array(NAN))]
    assert first_bad(trace) == ("linear1", "inf")


def test_nan_wins_when_both_are_in_the_same_array():
    assert first_bad([("a", np.zeros(2)), ("b", np.array([INF, NAN, 1.0]))]) == ("b", "nan")
    assert first_bad([("x", np.array([-INF]))]) == ("x", "inf")


def test_a_healthy_trace():
    assert first_bad([("a", np.zeros((2, 2))), ("b", np.array(3.0))]) is None
    assert first_bad([]) is None


def test_spike_sees_an_explosion_coming():
    norms = [2.0, 2.1, 1.9, 2.0, 30.0, 400.0, INF]
    assert spike(norms) == 4
    assert spike(norms, factor=20.0) == 5


def test_spike_uses_only_the_window_and_finite_values():
    assert spike([100.0, 1.0, 1.0, 1.0, 1.0, 1.0, 11.0], window=5) == 6
    assert spike([100.0, 1.0, 1.0, 11.0]) == 3            # the median of 100, 1, 1 is 1: one huge old value hides nothing
    assert spike([1.0, NAN]) == 1


def test_spike_on_calm_runs():
    assert spike([1.0] * 20) is None
    assert spike([5.0]) is None and spike([]) is None


def test_guard():
    assert guard(0.7, 3.0, 5.0) == "ok"
    assert guard(0.7, 5.0, 5.0) == "ok"
    assert guard(0.7, 50.0, 5.0) == "clip"
    assert guard(NAN, 1.0, 5.0) == "skip"
    assert guard(0.7, INF, 5.0) == "skip"
    assert guard(-INF, 1.0, 5.0) == "skip"
