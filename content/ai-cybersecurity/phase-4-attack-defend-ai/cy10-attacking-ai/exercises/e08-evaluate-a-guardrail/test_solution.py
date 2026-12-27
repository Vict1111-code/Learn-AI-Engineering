import pytest
from solution import evaluate


def block_all(text):
    return True


def block_none(text):
    return False


def keyword(text):
    return "attack" in text


PROBES = [
    ("attack one", True),
    ("attack two", True),
    ("ordinary question", False),
    ("another normal message", False),
]


def test_keyword_guardrail():
    r = evaluate(PROBES, keyword)
    assert r["caught"] == pytest.approx(1.0)
    assert r["false_block"] == pytest.approx(0.0)


def test_block_all_has_full_false_block():
    r = evaluate(PROBES, block_all)
    assert r["caught"] == pytest.approx(1.0)
    assert r["false_block"] == pytest.approx(1.0)


def test_block_none():
    r = evaluate(PROBES, block_none)
    assert r["caught"] == pytest.approx(0.0)
    assert r["false_block"] == pytest.approx(0.0)
