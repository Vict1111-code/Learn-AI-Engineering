import pytest
from solution import confusion_matrix, macro_f1, per_class, top_confusions

LABELS = ["delivery", "refund", "account", "human"]
TRUE = ["delivery"] * 6 + ["refund"] * 4 + ["account"] * 3 + ["human"] * 2
PRED = (["delivery"] * 5 + ["refund"]
        + ["refund", "refund", "delivery", "delivery"]
        + ["account", "account", "refund"]
        + ["delivery", "human"])


def test_confusion_matrix():
    m = confusion_matrix(TRUE, PRED, LABELS)
    assert m == [[5, 1, 0, 0], [2, 2, 0, 0], [0, 1, 2, 0], [1, 0, 0, 1]]
    assert sum(map(sum, m)) == len(TRUE)


def test_confusion_matrix_errors():
    with pytest.raises(ValueError):
        confusion_matrix(["refund"], ["refund", "human"], LABELS)
    with pytest.raises(ValueError):
        confusion_matrix(["refund"], ["billing"], LABELS)


def test_per_class():
    s = per_class(TRUE, PRED, LABELS)
    assert s["delivery"] == {"precision": 0.625, "recall": 0.8333, "f1": 0.7143, "support": 6}
    assert s["human"] == {"precision": 1.0, "recall": 0.5, "f1": 0.6667, "support": 2}
    assert s["refund"]["precision"] == 0.5


def test_a_label_never_predicted():
    s = per_class(["human", "delivery"], ["delivery", "delivery"], LABELS)
    assert s["human"] == {"precision": 0.0, "recall": 0.0, "f1": 0.0, "support": 1}
    assert s["account"]["support"] == 0


def test_macro_f1_weights_small_classes_equally():
    assert macro_f1(TRUE, PRED, LABELS) == 0.6702
    accuracy = sum(t == p for t, p in zip(TRUE, PRED)) / len(TRUE)
    assert round(accuracy, 4) == 0.6667


def test_top_confusions():
    assert top_confusions(TRUE, PRED) == [(("refund", "delivery"), 2), (("account", "refund"), 1), (("delivery", "refund"), 1)]
    assert top_confusions(TRUE, TRUE) == []
