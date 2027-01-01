import pytest
from solution import bleu1, disagreements, lcs_len, rouge_l, tokens

REF = "Refunds take 5 to 10 working days."


def test_tokens():
    assert tokens("Refunds take 5-10 days!") == ["refunds", "take", "5", "10", "days"]
    assert tokens("...") == []


def test_lcs_len():
    assert lcs_len(list("abcde"), list("ace")) == 3
    assert lcs_len([], ["a"]) == 0
    assert lcs_len("the refund is not ready".split(), "the refund is ready".split()) == 4


def test_rouge_l():
    assert rouge_l(REF, REF) == 1.0
    assert rouge_l("Refunds take 10 working days.", REF) == 0.8333
    assert rouge_l("Call us.", REF) == 0.0


def test_bleu1_brevity_penalty():
    assert bleu1(REF, REF) == 1.0
    assert bleu1("Refunds take 5 days.", REF) == 0.4724
    assert bleu1("", REF) == 0.0
    assert bleu1("days days days days days days days", REF) == pytest.approx(0.1429)


def test_similar_words_opposite_meaning():
    wrong = "Refunds do not take 5 to 10 working days."
    assert rouge_l(wrong, REF) == 0.875


def test_disagreements():
    cases = [
        {"id": "c1", "output": "Refunds do not take 5 to 10 working days.", "reference": REF, "correct": False},
        {"id": "c2", "output": "Expect your money back within two weeks.", "reference": REF, "correct": True},
        {"id": "c3", "output": REF, "reference": REF, "correct": True},
        {"id": "c4", "output": "Call us.", "reference": REF, "correct": False},
    ]
    assert disagreements(cases) == {"high_but_wrong": ["c1"], "low_but_right": ["c2"]}
