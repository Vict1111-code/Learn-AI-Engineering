from solution import uncovered

SURFACE = ["training_data", "model", "prompt", "retrieval", "tools", "output"]


def test_finds_uncovered():
    m = {"prompt": "separation", "output": "parsing"}
    assert uncovered(SURFACE, m) == ["training_data", "model", "retrieval", "tools"]


def test_keeps_order():
    m = {"model": "x"}
    assert uncovered(SURFACE, m) == ["training_data", "prompt", "retrieval", "tools", "output"]


def test_all_covered():
    m = {r: "x" for r in SURFACE}
    assert uncovered(SURFACE, m) == []


def test_none_covered():
    assert uncovered(SURFACE, {}) == SURFACE
