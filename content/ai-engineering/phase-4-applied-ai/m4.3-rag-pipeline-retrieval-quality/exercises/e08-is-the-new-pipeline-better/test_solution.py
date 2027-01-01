import numpy as np
import pytest
from solution import bootstrap_interval, compare, paired_scores, reciprocal_rank, verdict

GOLDEN = {"q2": {"p5"}, "q1": {"p1", "p9"}, "q3": {"p7"}}
RUN_A = {"q1": ["p3", "p1"], "q2": ["p5"], "q3": ["p2", "p4", "p8"]}
RUN_B = {"q1": ["p9", "p3"], "q2": ["p6", "p5"]}


def test_reciprocal_rank():
    assert reciprocal_rank(["x", "y", "p7"], {"p7"}) == pytest.approx(1 / 3)
    assert reciprocal_rank([], {"p7"}) == 0.0


def test_paired_scores_are_sorted_and_missing_is_zero():
    assert paired_scores(GOLDEN, RUN_A, RUN_B) == [(0.5, 1.0), (1.0, 0.5), (0.0, 0.0)]


def test_compare():
    c = compare(paired_scores(GOLDEN, RUN_A, RUN_B))
    assert (c["wins"], c["losses"], c["ties"]) == (1, 1, 1)
    assert c["mean_diff"] == pytest.approx(0.0)
    assert compare([]) == {"wins": 0, "losses": 0, "ties": 0, "mean_diff": 0.0}


def test_bootstrap_is_seeded_and_ordered():
    pairs = [(0.5, 1.0), (1.0, 1.0), (0.0, 0.5), (0.33, 0.33), (1.0, 0.5)] * 4
    low, high = bootstrap_interval(pairs, n_boot=500, seed=1)
    assert type(low) is float and low < high
    assert (low, high) == bootstrap_interval(pairs, n_boot=500, seed=1)
    mean = compare(pairs)["mean_diff"]
    assert low <= mean <= high


def test_a_clear_win_and_a_coin_flip():
    clear = [(0.5, 1.0)] * 30 + [(1.0, 1.0)] * 10
    low, high = bootstrap_interval(clear, seed=0)
    assert verdict(low, high) == "B is better" and low > 0.25
    noisy = [(0.0, 1.0), (1.0, 0.0)] * 10 + [(0.5, 0.6)]
    assert verdict(*bootstrap_interval(noisy, seed=0)) == "no clear difference"
    worse = [(1.0, 0.2)] * 12
    assert verdict(*bootstrap_interval(worse, seed=0)) == "A is better"


def test_bootstrap_matches_the_recipe():
    pairs = [(0.2, 0.9), (0.5, 0.5), (1.0, 0.25), (0.0, 1.0)]
    diffs = np.array([b - a for a, b in pairs])
    rng = np.random.default_rng(7)
    means = diffs[rng.integers(0, 4, size=(300, 4))].mean(axis=1)
    want = np.percentile(means, [5.0, 95.0])
    got = bootstrap_interval(pairs, n_boot=300, seed=7, level=0.90)
    assert got == pytest.approx(tuple(want.tolist()))
    with pytest.raises(ValueError):
        bootstrap_interval([])
