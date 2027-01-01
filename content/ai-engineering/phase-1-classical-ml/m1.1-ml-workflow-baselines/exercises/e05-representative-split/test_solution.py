import numpy as np
import pytest
from solution import class_shares, is_representative, max_share_gap, ordered_split


def sorted_export():
    y = np.zeros(1000, dtype=int)
    y[850:] = 1                      # defaults at the end of the file
    return y


def test_ordered_split_takes_the_tail():
    train, test = ordered_split(10, 0.2)
    assert train.tolist() == list(range(8))
    assert test.tolist() == [8, 9]


def test_ordered_split_rounds_and_covers_everything():
    train, test = ordered_split(7, 0.3)
    assert len(test) == 2
    assert sorted(train.tolist() + test.tolist()) == list(range(7))


def test_shares_of_a_sorted_export():
    y = sorted_export()
    train, test = ordered_split(len(y), 0.2)
    s = class_shares(y, train, test)
    assert list(s) == [0, 1]
    assert s[1] == pytest.approx((0.0, 0.75))
    assert s[0] == pytest.approx((1.0, 0.25))
    assert isinstance(s[1][0], float)


def test_gap_and_verdict_for_the_bad_split():
    y = sorted_export()
    train, test = ordered_split(len(y), 0.2)
    assert max_share_gap(y, train, test) == pytest.approx(0.75)
    assert is_representative(y, train, test) is False


def test_a_shuffled_stratified_split_passes():
    y = sorted_export()
    rng = np.random.default_rng(0)
    test = np.sort(np.concatenate([rng.choice(850, 170, replace=False),
                                   850 + rng.choice(150, 30, replace=False)]))
    train = np.setdiff1d(np.arange(1000), test)
    assert max_share_gap(y, train, test) == pytest.approx(0.0)
    assert is_representative(y, train, test)


def test_string_labels_and_tolerance():
    y = np.array(["stay", "stay", "leave", "stay", "leave", "stay"])
    s = class_shares(y, [0, 1, 2, 3], [4, 5])
    assert list(s) == ["leave", "stay"]
    assert s["leave"] == pytest.approx((0.25, 0.5))
    assert is_representative(y, [0, 1, 2, 3], [4, 5], tol=0.25)
    assert not is_representative(y, [0, 1, 2, 3], [4, 5], tol=0.2)


def test_empty_side_counts_as_zero_share():
    s = class_shares([0, 1, 1], [0, 1, 2], [])
    assert s[1] == pytest.approx((2 / 3, 0.0))
