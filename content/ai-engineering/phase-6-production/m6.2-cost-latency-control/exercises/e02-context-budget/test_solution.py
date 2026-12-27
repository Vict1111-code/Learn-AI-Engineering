import pytest

from solution import count_tokens, fit_context


def words(n, w="x"):
    return " ".join([w] * n)


def test_count_tokens():
    assert count_tokens("") == 0
    assert count_tokens("one two three") == 4
    assert count_tokens(words(30)) == 40


SYSTEM = words(30)      # 40 tokens
QUESTION = words(3)     # 4 tokens


def test_everything_fits():
    history = [words(3, "a"), words(3, "b")]
    chunks = [(words(6, "c"), 0.5), (words(6, "d"), 0.9)]
    out = fit_context(SYSTEM, history, chunks, QUESTION, budget=200, reserve_output=50)
    assert out["history"] == history
    assert out["chunks"] == [words(6, "d"), words(6, "c")]
    assert out["tokens"] == 40 + 4 + 4 + 4 + 8 + 8


def test_priority_order():
    history = [words(3, "h0"), words(3, "h1"), words(3, "h2"), words(3, "h3")]   # 4 tokens each
    chunks = [(words(15, "low"), 0.2), (words(15, "high"), 0.8), (words(30, "big"), 0.9)]   # 20, 20, 40
    out = fit_context(SYSTEM, history, chunks, QUESTION, budget=100, reserve_output=20)
    # limit 80: 44 fixed + h3 + h2 (8) = 52; big (40) skipped; high (20) = 72; low skipped; h1 (4) = 76; h0 = 80
    assert out["history"] == history
    assert out["chunks"] == [words(15, "high")]
    assert out["tokens"] == 80


def test_older_history_only_if_room():
    history = [words(30, "old"), words(3, "a"), words(3, "b")]
    out = fit_context(SYSTEM, history, [(words(15, "c"), 1.0)], QUESTION, budget=90, reserve_output=10)
    assert out["history"] == [words(3, "a"), words(3, "b")]
    assert out["chunks"] == [words(15, "c")]
    assert out["tokens"] == 72


def test_too_small():
    with pytest.raises(ValueError):
        fit_context(SYSTEM, [], [], QUESTION, budget=60, reserve_output=20)
