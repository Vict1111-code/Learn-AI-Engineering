from solution import coverage

SURFACE = ["training_data", "model", "prompt", "retrieval", "tools", "output"]


def test_partial():
    c = {"prompt": "x", "tools": "y", "output": "z", "model": "w"}
    r = coverage(SURFACE, c)
    assert r["covered"] == ["model", "prompt", "tools", "output"]
    assert r["open"] == ["training_data", "retrieval"]


def test_all_open():
    r = coverage(SURFACE, {})
    assert r["covered"] == []
    assert r["open"] == SURFACE


def test_all_covered():
    c = {r: "x" for r in SURFACE}
    assert coverage(SURFACE, c)["open"] == []
