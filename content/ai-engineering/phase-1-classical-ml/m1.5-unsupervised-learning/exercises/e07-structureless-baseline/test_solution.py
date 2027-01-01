import numpy as np
import pytest
from solution import standardise, uniform_like, baseline_scores, verdict


def customers(seed=0):
    r = np.random.default_rng(seed)
    return np.column_stack([r.normal(35, 10, 500), r.normal(6, 2, 500), r.normal(250000, 90000, 500)])


def test_standardise_gives_mean_zero_std_one_and_returns_its_numbers():
    X = customers()
    Z, mean, std = standardise(X)
    assert np.allclose(Z.mean(axis=0), 0) and np.allclose(Z.std(axis=0), 1)
    assert np.allclose(mean, X.mean(axis=0)) and np.allclose(std, X.std(axis=0))


def test_a_constant_column_does_not_divide_by_zero():
    X = np.array([[1.0, 5.0], [3.0, 5.0], [5.0, 5.0]])
    Z, _, std = standardise(X)
    assert std[1] == 1.0 and np.all(Z[:, 1] == 0)


def test_uniform_like_keeps_size_and_each_columns_range():
    X = customers()
    U = uniform_like(X, seed=3)
    assert U.shape == X.shape
    assert np.all(U.min(axis=0) >= X.min(axis=0)) and np.all(U.max(axis=0) <= X.max(axis=0))
    # it fills the range, not just the middle: the spread is close to that of a uniform on the range
    width = X.max(axis=0) - X.min(axis=0)
    assert np.allclose(U.std(axis=0), width / np.sqrt(12), rtol=0.15)


def test_uniform_like_is_reproducible_and_seeds_differ():
    X = customers()
    assert np.array_equal(uniform_like(X, 1), uniform_like(X, 1))
    assert not np.array_equal(uniform_like(X, 1), uniform_like(X, 2))


def test_baseline_scores_run_the_score_on_fresh_noise_each_time():
    X = customers()
    seen = []

    def score(Z, k):
        seen.append((Z.shape, k, round(float(Z[0, 0]), 9)))
        return Z[:, 0].mean() / 100

    out = baseline_scores(X, 4, score, repeats=3, seed=10)
    assert len(out) == 3 and all(isinstance(v, float) for v in out)
    assert [s[:2] for s in seen] == [(X.shape, 4)] * 3
    assert seen[0][2] == round(float(uniform_like(X, 10)[0, 0]), 9)
    assert seen[2][2] == round(float(uniform_like(X, 12)[0, 0]), 9)
    with pytest.raises(ValueError):
        baseline_scores(X, 4, score, repeats=0)


def test_verdict_needs_a_clear_margin_over_the_best_noise_score():
    assert verdict(0.676, [0.367, 0.387, 0.371]) == "structure"
    assert verdict(0.42, [0.367, 0.387, 0.371]) == "no better than noise"
    assert verdict(0.42, [0.367, 0.387, 0.371], margin=0.0) == "structure"
    with pytest.raises(ValueError):
        verdict(0.5, [])
