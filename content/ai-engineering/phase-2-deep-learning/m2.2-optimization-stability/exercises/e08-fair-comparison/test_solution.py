import math

import pytest
from solution import mean_and_std, pick_best, stable_range, verdict

NAN = float("nan")


def test_mean_and_sample_std():
    m, s = mean_and_std([0.970, 0.974, 0.978])
    assert m == pytest.approx(0.974)
    assert s == pytest.approx(0.004)
    assert mean_and_std([0.5]) == (0.5, 0.0)
    with pytest.raises(ValueError):
        mean_and_std([])


def test_pick_best_skips_diverged_rates():
    sweep = {0.01: [0.30, 0.32, 0.31], 0.03: [0.20, 0.22, 0.21], 0.1: [0.10, NAN, 0.11], 0.3: [math.inf] * 3}
    lr, mean = pick_best(sweep)
    assert lr == 0.03 and mean == pytest.approx(0.21)


def test_pick_best_with_nothing_left():
    with pytest.raises(ValueError):
        pick_best({0.1: [NAN], 1.0: [math.inf, 0.2]})


def test_stable_range():
    acc = {0.001: [0.950, 0.952], 0.003: [0.968, 0.970], 0.01: [0.976, 0.978],
           0.03: [0.972, 0.970], 0.1: [0.960, 0.958], 0.3: [NAN, 0.2]}
    assert stable_range(acc) == [0.003, 0.01, 0.03]
    assert stable_range(acc, within=0.001) == [0.01]


def test_verdict_no_clear_winner_within_the_noise():
    adam = [0.980, 0.975, 0.985, 0.978, 0.982]
    adamw = [0.981, 0.976, 0.984, 0.979, 0.980]
    assert verdict(adam, adamw, "Adam", "AdamW") == "no clear winner"


def test_verdict_names_a_real_winner():
    sgd = [0.972, 0.973, 0.974, 0.973, 0.973]
    momentum = [0.980, 0.981, 0.979, 0.980, 0.980]
    assert verdict(sgd, momentum, "SGD", "Momentum") == "Momentum wins by 0.007"
    assert verdict(momentum, sgd, "Momentum", "SGD") == "Momentum wins by 0.007"
