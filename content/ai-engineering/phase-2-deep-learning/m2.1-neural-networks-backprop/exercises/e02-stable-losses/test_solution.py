import warnings

import numpy as np
import pytest
from solution import bce_with_logits, cross_entropy, cross_entropy_grad, log_softmax

rng = np.random.default_rng(0)
Z = rng.normal(0, 2, (6, 4))
Y = np.array([0, 3, 1, 1, 2, 0])


@pytest.fixture(autouse=True)
def warnings_are_errors():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        yield


def test_bce_equals_the_textbook_formula_for_small_logits():
    z, y = np.array([-1.5, 0.0, 2.0]), np.array([0, 1, 1])
    p = 1 / (1 + np.exp(-z))
    assert bce_with_logits(z, y) == pytest.approx(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def test_bce_for_huge_logits():
    assert bce_with_logits(np.array([1000.0]), np.array([0])) == pytest.approx(1000)
    assert bce_with_logits(np.array([-1000.0]), np.array([1])) == pytest.approx(1000)
    assert bce_with_logits(np.array([1000.0]), np.array([1])) == pytest.approx(0)


def test_log_softmax_rows_are_probabilities():
    assert np.exp(log_softmax(Z)).sum(axis=1) == pytest.approx(np.ones(6))


def test_adding_a_constant_to_a_row_changes_nothing():
    assert log_softmax(Z + 500) == pytest.approx(log_softmax(Z))


def test_log_softmax_for_huge_logits():
    assert log_softmax(np.array([[1000.0, 0.0, -1000.0]])) == pytest.approx(np.array([[0, -1000, -2000]]))


def test_guessing_costs_log_of_the_number_of_classes():
    assert cross_entropy(np.zeros((5, 10)), np.arange(5)) == pytest.approx(np.log(10))


def test_two_classes_agree_with_bce():
    z, y = np.array([0.3, -1.2, 2.5]), np.array([1, 0, 0])
    assert cross_entropy(np.c_[np.zeros(3), z], y) == pytest.approx(bce_with_logits(z, y))


def test_gradient_matches_a_numeric_check():
    num, h = np.zeros_like(Z), 1e-5
    for i in np.ndindex(Z.shape):
        up, down = Z.copy(), Z.copy()
        up[i] += h
        down[i] -= h
        num[i] = (cross_entropy(up, Y) - cross_entropy(down, Y)) / (2 * h)
    assert cross_entropy_grad(Z, Y) == pytest.approx(num, abs=1e-7)


def test_gradient_rows_sum_to_zero_and_input_is_unchanged():
    before = Z.copy()
    assert cross_entropy_grad(Z, Y).sum(axis=1) == pytest.approx(np.zeros(6), abs=1e-12)
    assert np.array_equal(Z, before)


def test_a_very_wrong_answer_still_gets_a_full_gradient():
    g = cross_entropy_grad(np.array([[1000.0, 0.0]]), np.array([1]))
    assert g == pytest.approx(np.array([[1.0, -1.0]]))
