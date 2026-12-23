import numpy as np
import pytest
from solution import kmeanspp_init, assign, update_centers, inertia, kmeans


def blobs(seed=0, per=60, sep=20.0, std=0.5):
    r = np.random.default_rng(seed)
    means = np.array([[0, 0], [sep, 0], [0, sep]], float)
    X = np.vstack([m + r.normal(scale=std, size=(per, 2)) for m in means])
    y = np.repeat([0, 1, 2], per)
    return X, y


def test_init_returns_k_distinct_data_rows_and_is_reproducible():
    X, _ = blobs()
    c = kmeanspp_init(X, 3, seed=1)
    assert c.shape == (3, 2)
    assert all(any(np.allclose(row, x) for x in X) for row in c)
    assert np.array_equal(c, kmeanspp_init(X, 3, seed=1))


def test_init_spreads_across_far_blobs():
    X, _ = blobs()
    hits = 0
    for s in range(20):
        c = kmeanspp_init(X, 3, seed=s)
        near = {int(np.argmin([np.linalg.norm(row - m) for m in ([0, 0], [20, 0], [0, 20])])) for row in c}
        hits += len(near) == 3
    assert hits >= 18          # k-means++ almost always hits all three blobs


def test_assign_nearest_and_ties_to_lower_index():
    centers = np.array([[0.0, 0.0], [2.0, 0.0]])
    assert assign(np.array([[0.1, 0], [1.9, 0], [1.0, 0]]), centers).tolist() == [0, 1, 0]


def test_update_means_and_empty_cluster_keeps_old_centre():
    X = np.array([[0.0, 0], [2, 0], [10, 10]])
    labels = np.array([0, 0, 1])
    centers = np.array([[5.0, 5], [9, 9], [-3, -3]])
    new = update_centers(X, labels, centers)
    assert np.allclose(new[0], [1, 0]) and np.allclose(new[1], [10, 10])
    assert np.allclose(new[2], [-3, -3])


def test_inertia_value():
    X = np.array([[0.0, 0], [2, 0]])
    assert inertia(X, np.array([0, 0]), np.array([[1.0, 0]])) == pytest.approx(2.0)


def test_recovers_three_blobs_for_many_seeds():
    X, y = blobs()
    for s in range(10):
        centers, labels, inert = kmeans(X, 3, seed=s)
        assert len(set(labels.tolist())) == 3
        # each true blob maps to exactly one cluster
        assert all(len(set(labels[y == g].tolist())) == 1 for g in range(3))
        assert inert < 3 * 60 * 2 * 0.5 ** 2 * 1.5


def test_inertia_never_increases_between_iterations():
    r = np.random.default_rng(3)
    X = r.normal(size=(200, 3))
    centers = kmeanspp_init(X, 4, seed=0)
    labels = assign(X, centers)
    last = inertia(X, labels, centers)
    for _ in range(10):
        centers = update_centers(X, labels, centers)
        labels = assign(X, centers)
        now = inertia(X, labels, centers)
        assert now <= last + 1e-9
        last = now


def test_more_clusters_never_raise_inertia_much_and_k1_is_total_variance():
    r = np.random.default_rng(4)
    X = r.normal(size=(300, 2))
    _, _, i1 = kmeans(X, 1)
    assert i1 == pytest.approx(((X - X.mean(0)) ** 2).sum())
    _, _, i5 = kmeans(X, 5)
    assert i5 < i1
