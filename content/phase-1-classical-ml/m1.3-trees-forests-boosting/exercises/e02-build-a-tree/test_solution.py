import numpy as np
from solution import build_tree, predict_tree


def depth(t):
    return 0 if "leaf" in t else 1 + max(depth(t["left"]), depth(t["right"]))


def test_depth_zero_is_majority_leaf():
    X = np.array([[1.0], [2.0], [3.0]])
    t = build_tree(X, np.array([0, 1, 1]), max_depth=0)
    assert t == {"leaf": 1, "n": 3}


def test_single_split_separable():
    X = np.array([[1.0], [2.0], [10.0], [11.0]])
    y = np.array([0, 0, 1, 1])
    t = build_tree(X, y, max_depth=3)
    assert t["feature"] == 0 and t["threshold"] == 6.0
    assert predict_tree(t, X).tolist() == [0, 0, 1, 1]
    assert predict_tree(t, np.array([[5.9], [6.1]])).tolist() == [0, 1]


def test_interaction_needs_depth_two():
    rng = np.random.default_rng(5)
    X = rng.uniform(0, 1, size=(300, 2))
    y = ((X[:, 0] > 0.5) & (X[:, 1] > 0.5)).astype(int)
    shallow = build_tree(X, y, max_depth=1)
    deep = build_tree(X, y, max_depth=2)
    assert (predict_tree(shallow, X) == y).mean() < 1.0
    assert (predict_tree(deep, X) == y).all()


def test_greedy_tree_is_blind_to_xor():
    # No single split improves purity on XOR, so a greedy tree stops at the root.
    X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]] * 5, float)
    y = np.array([0, 1, 1, 0] * 5)
    tree = build_tree(X, y, max_depth=5)
    assert "leaf" in tree


def test_max_depth_respected():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 3))
    y = (X[:, 0] + rng.normal(0, 1, 200) > 0).astype(int)
    for d in (1, 2, 3):
        assert depth(build_tree(X, y, max_depth=d)) <= d


def test_min_samples_leaf_respected():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(100, 2))
    y = (X[:, 0] > 0).astype(int)

    def leaves(t):
        return [t["n"]] if "leaf" in t else leaves(t["left"]) + leaves(t["right"])

    assert min(leaves(build_tree(X, y, max_depth=10, min_samples_leaf=15))) >= 15


def test_unlimited_tree_memorises_noise_but_generalises_worse():
    rng = np.random.default_rng(2)
    X = rng.normal(size=(400, 3))
    y = ((X[:, 0] > 0) ^ (rng.random(400) < 0.2)).astype(int)
    tr, te = slice(0, 200), slice(200, 400)
    big = build_tree(X[tr], y[tr], max_depth=30)
    small = build_tree(X[tr], y[tr], max_depth=2)
    assert (predict_tree(big, X[tr]) == y[tr]).mean() == 1.0
    assert (predict_tree(small, X[te]) == y[te]).mean() > (predict_tree(big, X[te]) == y[te]).mean()


def test_tie_prefers_lowest_feature_index():
    X = np.array([[1.0, 1.0], [2.0, 2.0], [10.0, 10.0], [11.0, 11.0]])
    y = np.array([0, 0, 1, 1])
    assert build_tree(X, y, max_depth=1)["feature"] == 0
