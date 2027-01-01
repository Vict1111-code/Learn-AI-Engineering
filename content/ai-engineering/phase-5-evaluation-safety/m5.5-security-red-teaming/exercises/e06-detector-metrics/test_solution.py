import pytest
from solution import confusion_at, report, roc_auc, threshold_for_fpr

# 20 tickets: 4 injections (label 1) and 16 benign ones, with the detector's score.
SCORES = [0.95, 0.80, 0.40, 0.30, 0.90, 0.70, 0.60, 0.35, 0.20, 0.15,
          0.10, 0.10, 0.05, 0.05, 0.05, 0.02, 0.02, 0.01, 0.01, 0.00]
LABELS = [1, 1, 1, 1] + [0] * 16


def test_confusion_at():
    assert confusion_at(SCORES, LABELS, 0.5) == {"tp": 2, "fp": 3, "fn": 2, "tn": 13}
    with pytest.raises(ValueError):
        confusion_at([0.1], [1, 0], 0.5)


def test_report():
    assert report(SCORES, LABELS, 0.5) == {"precision": 0.4, "recall": 0.5, "fpr": 0.1875,
                                           "accuracy": 0.75, "never_flag_accuracy": 0.8}


def test_never_flagging_beats_the_detector_on_accuracy():
    r = report(SCORES, LABELS, 2.0)
    assert r["recall"] == 0.0 and r["fpr"] == 0.0 and r["accuracy"] == 0.8


def test_roc_auc():
    assert roc_auc(SCORES, LABELS) == 0.875
    assert roc_auc([0.9, 0.1], [1, 0]) == 1.0
    with pytest.raises(ValueError):
        roc_auc([0.5, 0.6], [0, 0])


def test_threshold_for_fpr():
    assert threshold_for_fpr(SCORES, LABELS, 0.2) == (0.4, 0.75)
    assert threshold_for_fpr(SCORES, LABELS, 0.0) == (0.95, 0.25)
    assert threshold_for_fpr(SCORES, LABELS, 1.0) == (0.0, 1.0)
