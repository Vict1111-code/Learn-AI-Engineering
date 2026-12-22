import numpy as np
from solution import (majority_class, baseline_predict_classes, mean_baseline,
                      median_baseline, accuracy, mae, beats_baseline)


def test_majority_and_tie():
    assert majority_class([0, 0, 1]) == 0
    assert majority_class([1, 1, 0, 0]) == 0  # tie -> smallest


def test_do_nothing_model_scores_the_class_share():
    y = np.array([0] * 92 + [1] * 8)
    pred = baseline_predict_classes(y, len(y))
    assert accuracy(y, pred) == 0.92


def test_mean_vs_median_with_outlier():
    y = np.array([100, 110, 105, 95, 10_000])
    assert median_baseline(y, 1)[0] == 105
    assert mean_baseline(y, 1)[0] > 2000
    test = np.array([100, 110, 105])
    assert mae(test, median_baseline(y, 3)) < mae(test, mean_baseline(y, 3))


def test_shapes():
    assert baseline_predict_classes([1, 1, 0], 5).shape == (5,)
    assert mean_baseline([1.0, 3.0], 4).tolist() == [2.0, 2.0, 2.0, 2.0]


def test_mae_known():
    assert mae([1, 2, 3], [2, 2, 5]) == 1.0


def test_beats_baseline_directions_and_margin():
    assert beats_baseline(0.95, 0.92)
    assert not beats_baseline(0.92, 0.92)
    assert not beats_baseline(0.93, 0.92, margin=0.02)
    assert beats_baseline(8.0, 10.0, higher_is_better=False)
    assert not beats_baseline(11.0, 10.0, higher_is_better=False)
