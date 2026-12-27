import pytest
from solution import bradley_terry, elo, expected, ranking, win_probability

MATCHES = [
    ("v1", "v2", 0), ("v2", "v3", 1), ("v1", "v3", 0.5), ("v2", "v1", 1),
    ("v3", "v1", 0), ("v2", "v3", 1), ("v1", "v2", 0), ("v3", "v2", 0.5),
]


def test_expected():
    assert expected(1000, 1000) == 0.5
    assert round(expected(1400, 1000), 3) == 0.909
    assert round(expected(1000, 1400) + expected(1400, 1000), 9) == 1.0


def test_elo():
    r = elo(MATCHES)
    assert r == {"v1": 974.1, "v2": 1065.3, "v3": 960.6}
    assert round(sum(r.values()), 1) == 3000.0


def test_elo_depends_on_order():
    assert elo(MATCHES) != elo(list(reversed(MATCHES)))


def test_bradley_terry():
    s = bradley_terry(MATCHES)
    assert ranking(s) == ["v2", "v1", "v3"]
    assert abs(sum(s.values()) - 3) < 0.01
    assert s == bradley_terry(list(reversed(MATCHES)))


def test_bradley_terry_two_systems():
    s = bradley_terry([("a", "b", 1)] * 3 + [("a", "b", 0)])
    assert win_probability(s, "a", "b") == 0.75


def test_no_wins():
    with pytest.raises(ValueError):
        bradley_terry([("a", "b", 1), ("a", "b", 1)])


def test_ranking():
    assert ranking({"x": 1.0, "y": 2.0, "a": 1.0}) == ["y", "a", "x"]
