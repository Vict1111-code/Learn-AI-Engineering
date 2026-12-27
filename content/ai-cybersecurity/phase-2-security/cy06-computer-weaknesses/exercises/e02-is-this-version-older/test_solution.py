import pytest
from solution import compare, needs_update

# Every line was checked with the original: dpkg --compare-versions
CASES = [
    ("2.4.9", "2.4.58", -1),
    ("2.4.58", "2.4.58", 0),
    ("1.10", "1.9", 1),
    ("2.0~beta1", "2.0", -1),
    ("2.0~beta1", "2.0~beta2", -1),
    ("2.0", "2.0-1", -1),
    ("1:9.6p1-3ubuntu13.4", "1:9.6p1-3ubuntu13.13", -1),
    ("1:1.0", "9.9", 1),
    ("0:3.1", "3.1", 0),
    ("3.0.13-0ubuntu3.4", "3.0.13-0ubuntu3.18", -1),
    ("9.6p1", "9.6p2", -1),
    ("9.6", "9.6p1", -1),
    ("1.0a", "1.0+b", -1),
    ("1.0-1", "1.0-1~deb12u1", 1),
    ("1.2.3-4-5", "1.2.3-4-10", -1),
    ("1.00", "1.0", 0),
    ("5.2.21-2ubuntu4", "5.2.21-2ubuntu4.1", -1),
    ("1.0.", "1.0", 1),
    ("7.88.1-10+deb12u5", "7.88.1-10+deb12u14", -1),
    ("2.39-0ubuntu8.13", "2.39-0ubuntu8.2", 1),
    ("1.9.15p5-3ubuntu5", "1.9.15p5-3ubuntu5.24.04.1", -1),
    ("1~~", "1~", -1),
    ("1.0+dfsg-1", "1.0-9", 1),
    ("10", "9", 1),
]


@pytest.mark.parametrize("a, b, expected", CASES)
def test_like_dpkg(a, b, expected):
    assert compare(a, b) == expected


@pytest.mark.parametrize("a, b, expected", CASES)
def test_the_other_way_round(a, b, expected):
    assert compare(b, a) == -expected


def test_needs_update():
    assert needs_update("2.4.9", "2.4.58") is True
    assert needs_update("2.4.58", "2.4.58") is False
    assert needs_update("1:9.6p1-3ubuntu13.13", "1:9.6p1-3ubuntu13.4") is False


def test_sorting_a_list():
    from functools import cmp_to_key
    right = ["1.0~rc1", "1.0~rc2", "1.0", "1.0-1", "1.0-2", "1.0-10", "1.0a", "1.0.1", "1.2", "1.10", "1:0.1"]
    assert sorted(reversed(right), key=cmp_to_key(compare)) == right
