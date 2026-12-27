import numpy as np
from solution import standardize


def test_train_is_standardized():
    Xtr = np.array([[0.0], [2.0], [4.0]])            # mean 2, std about 1.633
    Xte = np.array([[2.0]])
    tr, te = standardize(Xtr, Xte)
    assert np.isclose(tr.mean(), 0.0)
    assert np.isclose(tr.std(), 1.0)


def test_test_uses_train_stats_not_its_own():
    Xtr = np.array([[0.0], [2.0], [4.0]])            # train mean 2, std ~1.633
    Xte = np.array([[2.0]])                           # equals the train mean -> must map to 0
    _, te = standardize(Xtr, Xte)
    assert np.isclose(te[0, 0], 0.0)                  # leaky (own-stats) scaling would give 0/1 -> 0 too, so check a harder case


def test_test_point_scaled_by_train():
    Xtr = np.array([[0.0], [10.0]])                   # mean 5, std 5
    Xte = np.array([[5.0], [10.0]])                   # should become 0 and 1 under TRAIN stats
    _, te = standardize(Xtr, Xte)
    assert np.allclose(te.ravel(), [0.0, 1.0])


def test_zero_std_column():
    Xtr = np.array([[3.0, 1.0], [3.0, 2.0]])          # column 0 has std 0
    Xte = np.array([[3.0, 1.5]])
    tr, te = standardize(Xtr, Xte)
    assert np.all(np.isfinite(tr)) and np.all(np.isfinite(te))
    assert te[0, 0] == 0.0                            # (3 - 3) / 1
