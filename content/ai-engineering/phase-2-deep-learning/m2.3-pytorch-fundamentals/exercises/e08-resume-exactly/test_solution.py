import json

import numpy as np
from solution import from_json, new_state, to_json, train

rng = np.random.default_rng(11)
X = rng.normal(size=(100, 3))
Y = X @ np.array([1.5, -2.0, 0.7]) + 0.1 * rng.normal(size=100)


def test_new_state():
    s = new_state(3, seed=4)
    assert np.array_equal(s["w"], np.zeros(3)) and np.array_equal(s["velocity"], np.zeros(3))
    assert s["step"] == 0
    assert s["rng"] == np.random.default_rng(4).bit_generator.state


def test_training_learns_and_counts():
    s = train(new_state(3), X, Y, steps=300)
    assert s["step"] == 300
    assert np.allclose(s["w"], [1.5, -2.0, 0.7], atol=0.1)


def test_given_state_is_not_changed():
    s = new_state(3)
    before = json.dumps(s["rng"])
    train(s, X, Y, steps=5)
    assert s["step"] == 0 and np.array_equal(s["w"], np.zeros(3))
    assert json.dumps(s["rng"]) == before


def test_json_round_trip_is_exact():
    s = train(new_state(3, seed=2), X, Y, steps=7)
    text = to_json(s)
    assert isinstance(text, str)
    back = from_json(text)
    assert np.array_equal(back["w"], s["w"]) and np.array_equal(back["velocity"], s["velocity"])
    assert back["step"] == 7 and back["rng"] == s["rng"]


def test_stop_and_continue_is_identical_to_the_bit():
    straight = train(new_state(3, seed=5), X, Y, steps=40)
    half = train(new_state(3, seed=5), X, Y, steps=15)
    resumed = train(from_json(to_json(half)), X, Y, steps=25)
    assert np.array_equal(resumed["w"], straight["w"])
    assert resumed["step"] == 40


def test_missing_pieces_change_the_result():
    straight = train(new_state(3, seed=5), X, Y, steps=40)
    half = from_json(to_json(train(new_state(3, seed=5), X, Y, steps=15)))
    no_velocity = dict(half, velocity=np.zeros(3))
    no_rng = dict(half, rng=np.random.default_rng(5).bit_generator.state)
    assert not np.array_equal(train(no_velocity, X, Y, steps=25)["w"], straight["w"])
    assert not np.array_equal(train(no_rng, X, Y, steps=25)["w"], straight["w"])
