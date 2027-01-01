import math

import pytest
from solution import epochs, learning_rate, schedule_table, steps_for, tokens_per_step


def test_tokens_per_step():
    assert tokens_per_step(16, 128) == 2048
    assert tokens_per_step(8, 2048, accumulation=4, gpus=8) == 524_288


def test_steps_for_rounds_up():
    assert steps_for(20_000_000_000, 8, 2048, 4, 8) == 38_147
    assert steps_for(2048, 16, 128) == 1 and steps_for(2049, 16, 128) == 2
    assert steps_for(1_228_800, 16, 128) == 600


def test_learning_rate_shape():
    assert learning_rate(0, 1000, 3e-3, 100) == pytest.approx(3e-5)
    assert learning_rate(99, 1000, 3e-3, 100) == pytest.approx(3e-3)
    assert learning_rate(100, 1000, 3e-3, 100) == pytest.approx(3e-3)
    assert learning_rate(550, 1000, 3e-3, 100) == pytest.approx(1.65e-3)
    assert learning_rate(1000, 1000, 3e-3, 100) == pytest.approx(3e-4)
    assert learning_rate(5000, 1000, 3e-3, 100) == pytest.approx(3e-4)
    rates = [learning_rate(s, 1000, 1.0, 100) for s in range(100, 1001)]
    assert all(a >= b for a, b in zip(rates, rates[1:]))


def test_bad_warmup():
    with pytest.raises(ValueError):
        learning_rate(0, 1500, 1e-3, 2000)


def test_schedule_table():
    table = schedule_table(1001, 1.0, 100, points=3)
    assert [s for s, _ in table] == [0, 500, 1000]
    assert table[0][1] == pytest.approx(0.01)
    assert table[1][1] == pytest.approx(0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * 400 / 901)))
    assert len(schedule_table(50, 1.0, 5)) == 5
    with pytest.raises(ValueError):
        schedule_table(50, 1.0, 5, points=1)


def test_epochs():
    assert epochs(20e9, 5e9) == 4.0
    assert epochs(1, 4) == 0.25
