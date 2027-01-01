import pytest
from solution import grid_search, param_grid, simplest_within

GRID = {"min_samples_leaf": [1, 10], "max_depth": [2, 6, 20]}


def fake_cv(p):
    """A pretend validation score: deeper helps a little, then stops helping."""
    depth_gain = {2: 0.70, 6: 0.810, 20: 0.812}[p["max_depth"]]
    return round(depth_gain - (0.002 if p["min_samples_leaf"] == 1 else 0.0), 4)


def test_grid_order_is_sorted_names_last_fastest():
    combos = param_grid(GRID)
    assert combos == [
        {"max_depth": 2, "min_samples_leaf": 1}, {"max_depth": 2, "min_samples_leaf": 10},
        {"max_depth": 6, "min_samples_leaf": 1}, {"max_depth": 6, "min_samples_leaf": 10},
        {"max_depth": 20, "min_samples_leaf": 1}, {"max_depth": 20, "min_samples_leaf": 10},
    ]


def test_single_setting_grid():
    assert param_grid({"lr": [0.1, 0.3]}) == [{"lr": 0.1}, {"lr": 0.3}]


def test_grid_search_calls_once_each_and_finds_the_best():
    seen = []

    def score(p):
        seen.append(p)
        return fake_cv(p)

    best, s, results = grid_search(score, GRID)
    assert len(seen) == 6 and seen == param_grid(GRID)
    assert best == {"max_depth": 20, "min_samples_leaf": 10}
    assert s == pytest.approx(0.812)
    assert [r[0] for r in results] == param_grid(GRID)


def test_grid_search_lower_is_better_and_ties():
    best, s, _ = grid_search(lambda p: abs(p["a"] - 2), {"a": [1, 3, 2, 4]}, higher_is_better=False)
    assert best == {"a": 2} and s == 0
    best, _, _ = grid_search(lambda p: 1.0, {"a": [5, 1, 3]})
    assert best == {"a": 5}                                    # ties keep the first


def test_simplest_within_noise_of_the_best():
    _, _, results = grid_search(fake_cv, GRID)
    depth = lambda p: p["max_depth"]
    assert simplest_within(results, 0.0, depth) == {"max_depth": 20, "min_samples_leaf": 10}
    assert simplest_within(results, 0.005, depth) == {"max_depth": 6, "min_samples_leaf": 1}
    assert simplest_within(results, 0.5, depth) == {"max_depth": 2, "min_samples_leaf": 1}


def test_simplest_within_for_a_loss():
    results = [({"rounds": 400}, 0.40), ({"rounds": 50}, 0.43), ({"rounds": 20}, 0.55)]
    rounds = lambda p: p["rounds"]
    assert simplest_within(results, 0.05, rounds, higher_is_better=False) == {"rounds": 50}
    assert simplest_within(results, 0.01, rounds, higher_is_better=False) == {"rounds": 400}
