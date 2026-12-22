import numpy as np
import pytest
from solution import silhouette_samples, silhouette_score


def test_hand_computed_two_clusters():
    X = np.array([[0.0], [1.0], [10.0], [11.0]])
    labels = np.array([0, 0, 1, 1])
    s = silhouette_samples(X, labels)
    # point 0: a=1, b=mean(10,11)=10.5 -> (10.5-1)/10.5
    assert s[0] == pytest.approx(9.5 / 10.5)
    # point 1: a=1, b=mean(9,10)=9.5
    assert s[1] == pytest.approx(8.5 / 9.5)


def test_singleton_cluster_is_zero_and_single_cluster_all_zero():
    X = np.array([[0.0], [1.0], [10.0]])
    s = silhouette_samples(X, np.array([0, 0, 1]))
    assert s[2] == 0.0
    assert np.all(silhouette_samples(X, np.array([0, 0, 0])) == 0.0)


def test_well_separated_blobs_score_high_and_wrong_labels_score_low():
    r = np.random.default_rng(0)
    X = np.vstack([r.normal(0, 0.3, (40, 2)), r.normal(8, 0.3, (40, 2))])
    good = np.repeat([0, 1], 40)
    bad = np.tile([0, 1], 40)
    assert silhouette_score(X, good) > 0.9
    assert silhouette_score(X, bad) < 0.1


def test_range_and_matches_sklearn_if_available():
    r = np.random.default_rng(1)
    X = r.normal(size=(120, 3))
    labels = r.integers(0, 4, 120)
    s = silhouette_samples(X, labels)
    assert s.min() >= -1 and s.max() <= 1
    sk = pytest.importorskip("sklearn.metrics")
    assert silhouette_score(X, labels) == pytest.approx(sk.silhouette_score(X, labels))
