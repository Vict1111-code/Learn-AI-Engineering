import pytest
from solution import corrected_rate, disagreements, scorecard, trustworthy

HUMAN = [1] * 80 + [0] * 40
JUDGE = [1] * 72 + [0] * 8 + [1] * 6 + [0] * 34


def test_scorecard():
    card = scorecard(HUMAN, JUDGE)
    assert card == {"tpr": 0.9, "tnr": 0.85, "precision": 0.923, "accuracy": 0.883}


def test_always_pass_judge():
    human = [1] * 9 + [0]
    card = scorecard(human, [1] * 10)
    assert card["accuracy"] == 0.9 and card["tnr"] == 0.0 and card["tpr"] == 1.0
    assert not trustworthy(card)


def test_never_pass_judge():
    assert scorecard([1, 0], [0, 0])["precision"] == 0.0


def test_scorecard_errors():
    with pytest.raises(ValueError):
        scorecard([1, 0], [1])
    with pytest.raises(ValueError):
        scorecard([], [])
    with pytest.raises(ValueError):
        scorecard([1, 1], [1, 0])


def test_disagreements():
    ids = ["a", "b", "c", "d", "e"]
    out = disagreements(ids, [1, 0, 1, 0, 1], [1, 1, 0, 1, 1])
    assert out == {"too_lenient": ["b", "d"], "too_strict": ["c"]}


def test_corrected_rate():
    assert corrected_rate(0.78, 0.9, 0.85) == 0.84
    assert corrected_rate(0.75, 0.9, 0.8) == 0.786
    assert corrected_rate(0.99, 0.9, 0.85) == 1.0
    assert corrected_rate(0.05, 0.9, 0.85) == 0.0
    with pytest.raises(ValueError):
        corrected_rate(0.5, 0.5, 0.5)


def test_trustworthy():
    assert trustworthy({"tpr": 0.9, "tnr": 0.85})
    assert not trustworthy({"tpr": 0.9, "tnr": 0.85}, min_rate=0.9)
    assert trustworthy({"tpr": 0.8, "tnr": 0.8})
