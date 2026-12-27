import numpy as np
import pytest
from solution import accuracy, bootstrap_interval, paired_counts, sign_test_p

# My measured results: SmolLM2-135M-Instruct (A) and Qwen2.5-0.5B-Instruct (B), right and in the requested format.
A = [False, False, False, False, False, False, False, True, False, False]
B = [False, True, True, False, False, True, False, False, True, True]


def test_accuracy():
    assert accuracy(A) == 0.1 and accuracy(B) == 0.5 and accuracy([True]) == 1.0
    with pytest.raises(ValueError):
        accuracy([])


def test_paired_counts():
    assert paired_counts(A, B) == {"both": 0, "only_a": 1, "only_b": 5, "neither": 4}
    assert paired_counts([True, True], [True, False]) == {"both": 1, "only_a": 1, "only_b": 0, "neither": 0}
    with pytest.raises(ValueError):
        paired_counts([True], [True, False])


def test_sign_test():
    assert sign_test_p(1, 5) == pytest.approx(0.21875) and sign_test_p(5, 1) == pytest.approx(0.21875)
    assert sign_test_p(0, 0) == 1.0 and sign_test_p(3, 3) == 1.0 and sign_test_p(0, 1) == 1.0
    assert sign_test_p(0, 6) == pytest.approx(0.03125) and sign_test_p(0, 5) == pytest.approx(0.0625)


def test_ten_questions_are_not_enough():
    low, high = bootstrap_interval(A, B)
    assert low <= 0 < high and high == pytest.approx(0.8)
    assert bootstrap_interval(A, B) == bootstrap_interval(A, B, seed=0)


def test_many_questions_can_separate_the_same_rates():
    rng = np.random.default_rng(1)
    a, b = rng.random(200) < 0.1, rng.random(200) < 0.5
    low, high = bootstrap_interval(a, b)
    c = paired_counts(a, b)
    assert low > 0.2 and sign_test_p(c["only_a"], c["only_b"]) < 1e-6


def test_the_interval_uses_the_same_questions_for_both():
    same = [True, False] * 20
    assert bootstrap_interval(same, same) == (0.0, 0.0)
