import math

import numpy as np
import pytest
from solution import fill_with_user_means, low_rank, rmse_on, recommend

nan = float("nan")


def ratings(seed=0, users=30, films=12):
    r = np.random.default_rng(seed)
    true = 3.2 + r.normal(0, 0.4, (users, 1)) + r.normal(size=(users, 2)) @ r.normal(size=(2, films)) * 0.8
    hide = r.random((users, films)) < 0.2
    R = np.where(hide, np.nan, true)
    hidden = [(u, i, true[u, i]) for u in range(users) for i in range(films) if hide[u, i]]
    return R, hidden


def test_fill_uses_each_users_own_mean_and_overall_mean_for_empty_rows():
    R = np.array([[5, nan, 3], [nan, nan, nan], [2, 2, nan]], float)
    filled, means = fill_with_user_means(R)
    assert np.allclose(means, [4.0, 3.0, 2.0])          # row 2 has no ratings: mean of all 4 ratings
    assert np.allclose(filled, [[5, 4, 3], [3, 3, 3], [2, 2, 2]])
    assert math.isnan(R[0, 1])                          # the input is not changed


def test_rank_zero_is_the_user_mean_and_full_rank_keeps_known_ratings():
    R, _ = ratings()
    _, means = fill_with_user_means(R)
    assert np.allclose(low_rank(R, 0), means[:, None] * np.ones(R.shape[1]))
    P = low_rank(R, 12)
    known = ~np.isnan(R)
    assert np.allclose(P[known], R[known])


def test_two_tastes_beat_the_user_mean_on_hidden_ratings():
    R, hidden = ratings()
    base = rmse_on(hidden, low_rank(R, 0))
    two = rmse_on(hidden, low_rank(R, 2))
    assert two < 0.7 * base


def test_too_many_components_learn_the_filled_guesses():
    R, hidden = ratings()
    assert rmse_on(hidden, low_rank(R, 2)) < rmse_on(hidden, low_rank(R, 5))


def test_rmse_by_hand():
    P = np.array([[1.0, 2.0], [3.0, 4.0]])
    assert rmse_on([(0, 0, 2.0), (1, 1, 4.0)], P) == pytest.approx(math.sqrt(0.5))
    with pytest.raises(ValueError):
        rmse_on([], P)


def test_recommend_skips_seen_films_and_breaks_ties_by_index():
    R = np.array([[5, nan, nan, 1, nan]], float)
    P = np.array([[9.0, 3.0, 4.0, 9.0, 4.0]])
    assert recommend(R, P, 0, 2) == [2, 4]
    assert recommend(R, P, 0, 10) == [2, 4, 1]
