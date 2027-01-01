import numpy as np
import pytest
from solution import covariance_matrix, pca_eig, components_for


def wine_like(seed=0, n=200):
    r = np.random.default_rng(seed)
    latent = r.normal(size=(n, 2)) * [3.0, 1.0]
    W = r.normal(size=(2, 5))
    return latent @ W + r.normal(scale=0.05, size=(n, 5)) + [7, 0.5, 0.3, 2, 11]


def test_covariance_matches_numpy_and_keeps_input():
    X = wine_like()
    before = X.copy()
    assert np.allclose(covariance_matrix(X), np.cov(X, rowvar=False))
    assert np.array_equal(X, before)
    with pytest.raises(ValueError):
        covariance_matrix([[1.0, 2.0]])


def test_hand_example_two_columns():
    X = np.array([[0.0, 0.0], [2.0, 2.0], [4.0, 4.0]])
    mean, C, values, ratio = pca_eig(X, 2)
    assert np.allclose(mean, [2, 2])
    assert values[0] == pytest.approx(8.0) and values[1] == pytest.approx(0.0, abs=1e-12)
    assert np.allclose(C[0], [2 ** -0.5, 2 ** -0.5])
    assert ratio[0] == pytest.approx(1.0)


def test_sorted_orthonormal_and_sign_rule():
    _, C, values, ratio = pca_eig(wine_like(1), 5)
    assert np.all(np.diff(values) <= 1e-12)
    assert np.allclose(C @ C.T, np.eye(5), atol=1e-9)
    for row in C:
        assert row[np.argmax(np.abs(row))] > 0
    assert ratio.sum() == pytest.approx(1.0)


def test_same_answer_as_the_svd_route():
    X = wine_like(2)
    _, C, _, ratio = pca_eig(X, 3)
    _, S, Vt = np.linalg.svd(X - X.mean(axis=0), full_matrices=False)
    assert np.allclose(ratio, (S ** 2 / (S ** 2).sum())[:3])
    assert np.allclose(np.abs(C), np.abs(Vt[:3]), atol=1e-7)


def test_two_hidden_factors_need_two_components():
    _, _, _, ratio = pca_eig(wine_like(3), 5)
    assert components_for(ratio, 0.99) == 2


def test_components_for_edges():
    assert components_for([0.5, 0.3, 0.2], 0.5) == 1
    assert components_for([0.5, 0.3, 0.2], 0.8) == 2
    assert components_for([0.5, 0.3, 0.2], 0.81) == 3
    assert components_for([0.1] * 10, 1.0) == 10          # 0.1 ten times is 0.9999999999999999
    for bad in (0, -0.1, 1.5):
        with pytest.raises(ValueError):
            components_for([1.0], bad)
