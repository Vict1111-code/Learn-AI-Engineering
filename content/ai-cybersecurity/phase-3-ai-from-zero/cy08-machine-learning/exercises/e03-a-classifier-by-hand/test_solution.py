import numpy as np
from solution import fit, predict


def make():
    X = np.array([[0., 0.], [0., 1.], [1., 0.],
                  [9., 9.], [9., 8.], [8., 9.]])
    y = np.array([0, 0, 0, 1, 1, 1])
    return X, y


def test_centres():
    X, y = make()
    labels, centres = fit(X, y)
    assert list(labels) == [0, 1]
    assert np.allclose(centres[0], [1/3, 1/3])
    assert np.allclose(centres[1], [26/3, 26/3])


def test_predicts_nearest():
    X, y = make()
    labels, centres = fit(X, y)
    pred = predict(np.array([[1., 1.], [8., 8.]]), labels, centres)
    assert list(pred) == [0, 1]


def test_training_points_mostly_right():
    X, y = make()
    labels, centres = fit(X, y)
    assert float(np.mean(predict(X, labels, centres) == y)) == 1.0
