import pytest
from solution import metrics


def test_perfect():
    r = metrics([1, 0, 1, 0], [1, 0, 1, 0])
    assert r == {"precision": 1.0, "recall": 1.0, "f1": 1.0}


def test_known_counts():
    # true=[1,1,1,0,0], pred=[1,1,0,1,0] -> tp=2, fp=1, fn=1
    r = metrics([1, 1, 1, 0, 0], [1, 1, 0, 1, 0])
    assert r["precision"] == pytest.approx(2/3)
    assert r["recall"] == pytest.approx(2/3)
    assert r["f1"] == pytest.approx(2/3)


def test_fp_and_fn_not_swapped():
    # true 1s: index0. preds flag index0 (tp) and index1,2 (fp). fn=0.
    r = metrics([1, 0, 0], [1, 1, 1])
    assert r["recall"] == 1.0            # caught the one real positive
    assert r["precision"] == pytest.approx(1/3)   # 1 of 3 flags was real


def test_no_positives_predicted():
    r = metrics([1, 1], [0, 0])
    assert r == {"precision": 0.0, "recall": 0.0, "f1": 0.0}
