import pytest
from solution import cohen_kappa, confusions, observed_agreement, to_discuss, verdict

A = ["correct", "correct", "wrong", "partial", "correct", "wrong", "correct", "partial", "correct", "correct"]
B = ["correct", "partial", "wrong", "partial", "correct", "correct", "correct", "wrong", "correct", "correct"]
IDS = [f"q{i}" for i in range(10)]


def test_observed():
    assert observed_agreement(A, B) == 0.7
    with pytest.raises(ValueError):
        observed_agreement(A, B[:-1])
    with pytest.raises(ValueError):
        observed_agreement([], [])


def test_kappa():
    # pe = 0.6*0.6 + 0.2*0.2 + 0.2*0.2 = 0.44 -> (0.7 - 0.44) / 0.56
    assert cohen_kappa(A, B) == round(0.26 / 0.56, 4)
    assert cohen_kappa(["x"] * 5, ["x"] * 5) == 1.0
    assert cohen_kappa(["a", "b", "a", "b"], ["b", "a", "b", "a"]) == -1.0


def test_high_agreement_can_be_chance():
    a = ["correct"] * 9 + ["wrong"]
    b = ["correct"] * 8 + ["wrong", "correct"]
    assert observed_agreement(a, b) == 0.8 and cohen_kappa(a, b) < 0.0


def test_confusions():
    assert confusions(A, B) == {("correct", "partial"): 1, ("wrong", "correct"): 1, ("partial", "wrong"): 1}


def test_to_discuss_widest_first():
    assert to_discuss(IDS, A, B) == ["q5", "q1", "q7"]


def test_verdict():
    assert [verdict(k) for k in (0.85, 0.8, 0.79, 0.6, 0.45, 0.39, -0.2)] == \
        ["strong", "strong", "good", "good", "moderate", "weak", "weak"]
