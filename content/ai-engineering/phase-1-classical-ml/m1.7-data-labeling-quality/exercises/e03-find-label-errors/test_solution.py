import numpy as np
import pytest
from solution import class_thresholds, find_label_issues, review_precision

LABELS = np.array([0, 0, 0, 1, 1, 1])
PROBS = np.array([[0.9, 0.1], [0.8, 0.2], [0.1, 0.9], [0.2, 0.8], [0.3, 0.7], [0.95, 0.05]])


def test_thresholds_are_mean_confidence_per_labelled_class():
    assert class_thresholds(LABELS, PROBS) == pytest.approx([(0.9 + 0.8 + 0.1) / 3, (0.8 + 0.7 + 0.05) / 3])


def test_class_without_rows_gets_one():
    assert class_thresholds([0, 0], [[0.7, 0.2, 0.1], [0.5, 0.3, 0.2]]).tolist() == pytest.approx([0.6, 1.0, 1.0])


def test_finds_the_two_wrong_rows_most_suspicious_first():
    assert find_label_issues(LABELS, PROBS).tolist() == [5, 2]


def test_unsure_rows_are_not_flagged():
    labels = [0, 0, 1, 1, 0]
    probs = [[0.9, 0.1], [0.9, 0.1], [0.1, 0.9], [0.1, 0.9], [0.45, 0.55]]   # row 4 leans to 1, below the bar
    assert find_label_issues(labels, probs).tolist() == []


def test_a_hesitant_class_gets_a_lower_bar():
    # The model is never very sure about class 1, so 0.6 is confident for that class.
    labels = [0, 0, 0, 1, 1, 0]
    probs = [[0.99, 0.01], [0.99, 0.01], [0.99, 0.01], [0.45, 0.55], [0.45, 0.55], [0.4, 0.6]]
    assert find_label_issues(labels, probs).tolist() == [5]


def test_review_precision():
    assert review_precision([5, 2, 9], {5, 9}, top=2) == 0.5
    assert review_precision(np.array([5, 2, 9]), {5, 9}, top=10) == pytest.approx(2 / 3)
    assert review_precision([], {1}, top=5) == 0.0


def test_finds_most_flipped_labels_in_three_noisy_clusters():
    r = np.random.default_rng(0)
    truth = r.integers(0, 3, 900)
    centres = np.array([[0, 0], [4, 0], [0, 4]])
    X = centres[truth] + r.normal(size=(900, 2))
    labels = truth.copy()
    wrong = r.choice(900, 90, replace=False)
    labels[wrong] = (labels[wrong] + r.integers(1, 3, 90)) % 3
    d = ((X[:, None] - centres) ** 2).sum(-1)
    p = np.exp(-d / 2)
    issues = find_label_issues(labels, p / p.sum(1, keepdims=True))
    assert len(set(issues.tolist()) & set(wrong.tolist())) >= 75
    assert review_precision(issues, set(wrong.tolist()), 50) >= 0.95
