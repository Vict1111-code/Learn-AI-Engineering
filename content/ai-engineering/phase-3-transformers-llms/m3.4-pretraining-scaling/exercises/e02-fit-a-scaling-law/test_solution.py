import numpy as np
import pytest
from solution import (CHINCHILLA, REPLICATION, RUNS, best_split, chinchilla_loss, fit_offset_law, fit_pure_law,
                      leave_last_out, predict)

n, loss = RUNS["params"], RUNS["loss"]


def test_recovers_an_invented_law():
    x = np.logspace(5, 8, 6)
    E, A, alpha = fit_offset_law(x, 2.0 + 300 * x ** -0.4)
    assert E == pytest.approx(2.0, abs=0.02) and alpha == pytest.approx(0.4, abs=0.02)
    A2, alpha2 = fit_pure_law(x, 7 * x ** -0.1)
    assert A2 == pytest.approx(7) and alpha2 == pytest.approx(0.1)


def test_predict():
    assert predict((1.0, 100.0, 0.5), 10_000) == pytest.approx(2.0)
    assert predict((100.0, 0.5), 10_000) == pytest.approx(1.0)
    assert predict((1.0, 100.0, 0.5), np.array([100, 10_000])).shape == (2,)


def test_both_fit_the_five_runs():
    for fit, limit in ((fit_offset_law, 0.02), (fit_pure_law, 0.1)):
        rms = np.sqrt(((predict(fit(n, loss), n) - loss) ** 2).mean())
        assert rms < limit, f"{fit.__name__}: {rms:.3f}"


def test_the_offset_is_the_limit_of_the_data():
    E, _, alpha = fit_offset_law(n, loss)
    assert 4.2 < E < 4.4 and alpha > 0.3


def test_only_one_curve_predicts_the_largest_run():
    assert abs(leave_last_out(n, loss, fit_offset_law)) < 0.04
    assert leave_last_out(n, loss, fit_pure_law) < -0.12


def test_leave_last_out_sorts_first():
    order = [3, 0, 4, 1, 2]
    assert leave_last_out(n[order], loss[order], fit_offset_law) == pytest.approx(leave_last_out(n, loss, fit_offset_law))


def test_chinchilla_loss():
    assert chinchilla_loss(70e9, 1.4e12, CHINCHILLA) == pytest.approx(1.6934 + 406.4 / 70e9 ** 0.3392 + 410.7 / 1.4e12 ** 0.2849)
    assert chinchilla_loss(np.array([1e9, 1e10]), 2e10, REPLICATION).shape == (2,)


def test_best_split():
    flops = 6 * 70e9 * 1.4e12
    for c, low, high in ((CHINCHILLA, 50, 70), (REPLICATION, 15, 22)):
        size, tokens = best_split(flops, c)
        assert 6 * size * tokens == pytest.approx(flops, rel=1e-6)
        assert low < tokens / size < high, f"{tokens / size:.1f} tokens per parameter"
