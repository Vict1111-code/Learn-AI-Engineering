import numpy as np
import pytest
from solution import NumericPrep

TRAIN = np.array([[1.0, 10.0], [2.0, np.nan], [np.nan, 30.0], [9.0, 50.0]])


def test_learns_medians_means_and_stds_from_filled_columns():
    p = NumericPrep().fit(TRAIN)
    assert p.medians_ == pytest.approx([2.0, 30.0])
    assert p.means_ == pytest.approx([3.5, 30.0])
    assert p.stds_ == pytest.approx([np.std([1, 2, 2, 9]), np.std([10, 30, 30, 50])])


def test_training_rows_come_out_centred_with_unit_spread():
    Z = NumericPrep().fit_transform(TRAIN)
    assert not np.isnan(Z).any()
    assert Z.mean(axis=0) == pytest.approx([0, 0])
    assert Z.std(axis=0) == pytest.approx([1, 1])


def test_new_rows_use_training_numbers_not_their_own():
    p = NumericPrep().fit(TRAIN)
    before = (p.medians_.copy(), p.means_.copy(), p.stds_.copy())
    Z = p.transform(np.array([[100.0, np.nan], [100.0, 1000.0]]))
    assert Z[0] == pytest.approx([(100 - 3.5) / p.stds_[0], 0.0])
    assert abs(Z[:, 0].mean()) > 5            # re-fitting on these rows would have centred them at 0
    for old, new in zip(before, (p.medians_, p.means_, p.stds_)):
        assert np.array_equal(old, new)


def test_one_row_can_be_transformed_alone():
    p = NumericPrep().fit(TRAIN)
    batch = p.transform(TRAIN)
    alone = np.vstack([p.transform(TRAIN[i:i + 1]) for i in range(4)])
    assert alone == pytest.approx(batch)


def test_constant_and_empty_columns_do_not_divide_by_zero():
    X = np.array([[5.0, np.nan], [5.0, np.nan]])
    p = NumericPrep().fit(X)
    assert p.stds_.tolist() == [1.0, 1.0] and p.medians_.tolist() == [5.0, 0.0]
    assert p.transform(X).tolist() == [[0.0, 0.0], [0.0, 0.0]]


def test_input_is_not_changed_and_fit_is_required():
    X = TRAIN.copy()
    NumericPrep().fit_transform(X)
    assert np.array_equal(X, TRAIN, equal_nan=True)
    with pytest.raises(RuntimeError):
        NumericPrep().transform(TRAIN)
