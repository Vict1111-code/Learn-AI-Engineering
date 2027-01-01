import numpy as np
import pytest
from solution import best_and_worst_profiles, five_numbers, mean_of_lowest

# moisture %, beans per 100 g, fermentation days, quality (synthetic batches)
BATCHES = np.array([
    [7.5, 98, 6, 8],
    [8.0, 105, 5, 7],
    [6.9, 92, 7, 9],
    [9.1, 110, 3, 4],
    [7.2, 96, 6, 9],
    [8.6, 108, 4, 5],
    [7.8, 100, 5, 7],
    [9.4, 115, 2, 4],
    [7.0, 94, 7, 8],
    [8.2, 103, 4, 6],
], dtype=float)


def test_five_numbers_of_moisture():
    out = five_numbers(BATCHES[:, 0])
    assert set(out) == {"min", "p25", "median", "p75", "max"}
    assert out["min"] == 6.9 and out["max"] == 9.4
    assert out["median"] == pytest.approx(7.9)
    assert out["p25"] == pytest.approx(7.275)
    assert out["p75"] == pytest.approx(8.5)
    assert all(type(v) is float for v in out.values())


def test_five_numbers_leave_out_nan():
    out = five_numbers(np.array([1.0, np.nan, 3.0, 2.0]))
    assert out["median"] == 2.0 and out["min"] == 1.0 and out["max"] == 3.0
    with pytest.raises(ValueError):
        five_numbers(np.array([np.nan, np.nan]))


def test_quality_of_the_shortest_fermentations():
    # the two shortest are 2 and 3 days, with quality 4 and 4
    assert mean_of_lowest(BATCHES, key_col=2, target_col=3, fraction=0.2) == 4.0
    # 30 % of 10 rows is 3 rows: 2, 3 and the first 4-day batch (quality 5)
    assert mean_of_lowest(BATCHES, 2, 3, 0.3) == pytest.approx(13 / 3)


def test_lowest_leaves_out_missing_keys_and_keeps_one_row():
    d = np.array([[np.nan, 1.0], [5.0, 2.0], [4.0, 3.0]])
    assert mean_of_lowest(d, 0, 1, 0.1) == 3.0
    assert mean_of_lowest(d, 0, 1, 1.0) == 2.5
    with pytest.raises(ValueError):
        mean_of_lowest(d, 0, 1, 0)


def test_best_and_worst_profiles():
    best, worst = best_and_worst_profiles(BATCHES, quality_col=3)
    np.testing.assert_allclose(best, [7.05, 94.0, 6.5, 9.0])
    np.testing.assert_allclose(worst, [9.25, 112.5, 2.5, 4.0])


def test_input_is_not_changed():
    d = BATCHES.copy()
    mean_of_lowest(d, 2, 3)
    best_and_worst_profiles(d, 3)
    np.testing.assert_array_equal(d, BATCHES)
