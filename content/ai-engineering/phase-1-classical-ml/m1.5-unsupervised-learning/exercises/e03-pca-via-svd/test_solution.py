import numpy as np
import pytest
from solution import pca_fit, pca_transform, pca_inverse, reconstruction_error


def data(seed=0, n=300):
    r = np.random.default_rng(seed)
    latent = r.normal(size=(n, 2)) * [5.0, 2.0]
    W = r.normal(size=(2, 6))
    return latent @ W + r.normal(scale=0.1, size=(n, 6)) + 10


def test_components_are_orthonormal_and_ratios_sorted():
    mean, C, ratio = pca_fit(data(), 4)
    assert np.allclose(C @ C.T, np.eye(4), atol=1e-9)
    assert np.all(np.diff(ratio) <= 1e-12) and ratio.sum() <= 1 + 1e-12
    assert mean.shape == (6,)


def test_two_latent_factors_explain_almost_everything():
    _, _, ratio = pca_fit(data(), 6)
    assert ratio[:2].sum() > 0.99


def test_sign_rule():
    _, C, _ = pca_fit(data(1), 3)
    for row in C:
        assert row[np.argmax(np.abs(row))] > 0


def test_transform_inverse_roundtrip_with_all_components():
    X = data(2)
    mean, C, _ = pca_fit(X, 6)
    back = pca_inverse(pca_transform(X, mean, C), mean, C)
    assert np.allclose(back, X, atol=1e-9)


def test_reconstruction_error_shrinks_with_components_and_is_zero_at_full_rank():
    X = data(3)
    errs = [reconstruction_error(X, k) for k in range(1, 7)]
    assert all(a >= b - 1e-12 for a, b in zip(errs, errs[1:]))
    assert errs[-1] < 1e-18
    assert errs[1] < 0.01          # two components already capture the signal


def test_scores_have_variance_equal_to_singular_values():
    X = data(4)
    mean, C, ratio = pca_fit(X, 3)
    Z = pca_transform(X, mean, C)
    total_var = ((X - mean) ** 2).sum()
    assert np.allclose((Z ** 2).sum(axis=0) / total_var, ratio)
    assert np.allclose(np.corrcoef(Z.T) - np.eye(3), 0, atol=1e-9)


def test_matches_sklearn_if_available():
    sk = pytest.importorskip("sklearn.decomposition")
    X = data(5)
    mean, C, ratio = pca_fit(X, 3)
    p = sk.PCA(n_components=3).fit(X)
    assert np.allclose(ratio, p.explained_variance_ratio_)
    assert np.allclose(np.abs(C), np.abs(p.components_), atol=1e-8)
