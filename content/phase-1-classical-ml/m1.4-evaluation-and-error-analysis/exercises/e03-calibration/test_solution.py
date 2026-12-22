import numpy as np
import pytest
from solution import brier_score, reliability_bins, expected_calibration_error


def test_brier_known_values():
    assert brier_score([1, 0], [1.0, 0.0]) == 0.0
    assert brier_score([1, 0], [0.0, 1.0]) == 1.0
    assert brier_score([1, 0, 1, 0], [0.5] * 4) == pytest.approx(0.25)


def test_bins_skip_empty_and_put_one_in_last_bin():
    bins = reliability_bins([0, 1, 1], [0.05, 0.95, 1.0], n_bins=10)
    assert [b[2] for b in bins] == [1, 2]
    assert bins[1][0] == pytest.approx(0.975) and bins[1][1] == 1.0
    assert bins[0] == (pytest.approx(0.05), 0.0, 1)


def test_bin_counts_sum_to_n():
    rng = np.random.default_rng(1)
    p = rng.random(500)
    y = (rng.random(500) < p).astype(int)
    assert sum(c for _, _, c in reliability_bins(y, p, 7)) == 500


def test_perfectly_calibrated_data_has_small_ece():
    rng = np.random.default_rng(2)
    p = rng.random(20000)
    y = (rng.random(20000) < p).astype(int)
    assert expected_calibration_error(y, p) < 0.02


def test_overconfident_model_has_large_ece():
    rng = np.random.default_rng(3)
    true_p = rng.random(20000)
    y = (rng.random(20000) < true_p).astype(int)
    overconfident = np.clip((true_p - 0.5) * 3 + 0.5, 0, 1)   # pushed toward 0 and 1
    assert expected_calibration_error(y, overconfident) > 0.1


def test_ece_exact_small_case():
    # one bin around 0.8 where only half are positive: |0.5-0.8| = 0.3
    assert expected_calibration_error([1, 0], [0.8, 0.8], n_bins=10) == pytest.approx(0.3)
