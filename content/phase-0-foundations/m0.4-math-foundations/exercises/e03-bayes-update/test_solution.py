import pytest
from solution import posterior, update_many


def test_classic_case():
    assert posterior(0.005, 0.9, 0.01) == pytest.approx(0.0045 / (0.0045 + 0.00995), rel=1e-9)
    assert 0.3 < posterior(0.005, 0.9, 0.01) < 0.32


def test_prior_matters():
    assert posterior(0.5, 0.9, 0.01) > posterior(0.005, 0.9, 0.01)


def test_range_validation():
    with pytest.raises(ValueError):
        posterior(1.5, 0.9, 0.01)


def test_two_flags_raise_belief_more_than_one():
    one = update_many(0.005, [True], 0.9, 0.01)
    two = update_many(0.005, [True, True], 0.9, 0.01)
    assert two > one


def test_clean_result_lowers_belief():
    assert update_many(0.1, [False], 0.9, 0.01) < 0.1


def test_no_results_returns_prior():
    assert update_many(0.2, [], 0.9, 0.01) == 0.2
