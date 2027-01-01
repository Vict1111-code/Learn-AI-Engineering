import itertools

import numpy as np
import pytest
from solution import best_pairs, gap_matrix


def cost(gaps, pairs):
    return sum(gaps[i, j] ** 2 for i, j in pairs)


def brute_force_best(gaps):
    n = len(gaps)
    best = None
    for perm in itertools.permutations(range(n)):
        pairs = [tuple(sorted(perm[k:k + 2])) for k in range(0, n, 2)]
        c = cost(gaps, pairs)
        if best is None or c < best:
            best = c
    return best


def test_gap_matrix():
    g = gap_matrix(np.array([3.0, 1.0, 2.5]))
    assert g.shape == (3, 3)
    np.testing.assert_allclose(g, [[0, 2, 0.5], [-2, 0, -1.5], [-0.5, 1.5, 0]])


def test_four_teams():
    g = gap_matrix(np.array([1.0, 5.0, 1.5, 4.0]))
    assert best_pairs(g) == [(0, 2), (1, 3)]


def test_greedy_is_not_enough():
    # greedy pairs the closest two (1 and 2, gap 1), leaving 0 and 3 seven apart: 1 + 49 = 50.
    # the best round is (0, 1) and (2, 3): 16 + 4 = 20.
    g = gap_matrix(np.array([0.0, 4.0, 5.0, 7.0]))
    assert best_pairs(g) == [(0, 1), (2, 3)]


def test_every_team_plays_once_and_pairs_are_ordered():
    rng = np.random.default_rng(3)
    pairs = best_pairs(gap_matrix(rng.normal(size=8)))
    assert sorted(t for p in pairs for t in p) == list(range(8))
    assert all(i < j for i, j in pairs)
    assert pairs == sorted(pairs)


def test_matches_brute_force_on_a_table_from_a_model():
    rng = np.random.default_rng(11)
    g = rng.normal(0, 2, size=(6, 6))          # not symmetric on purpose
    assert cost(g, best_pairs(g)) == pytest.approx(brute_force_best(g))


def test_twelve_teams():
    # two clear groups of six: the best round never pairs across the groups
    strength = np.array([0.0, 10.0, 0.2, 10.3, 0.5, 10.7, 0.9, 11.2, 1.4, 11.8, 2.0, 12.5])
    pairs = best_pairs(gap_matrix(strength))
    assert pairs == [(0, 2), (1, 3), (4, 6), (5, 7), (8, 10), (9, 11)]


def test_odd_or_broken_tables_are_refused():
    with pytest.raises(ValueError):
        best_pairs(np.zeros((3, 3)))
    with pytest.raises(ValueError):
        best_pairs(np.zeros((4, 2)))
