import pytest
from solution import verdict


def test_attacker_who_got_in():
    assert verdict(48, True) == "ACT NOW"


def test_attacker_who_did_not_get_in():
    assert verdict(8, False) == "WATCH"


def test_tired_nurse():
    assert verdict(1, True) == "ok"
    assert verdict(0, True) == "ok"
    assert verdict(2, False) == "ok"


def test_the_edge():
    assert verdict(4, False) == "ok"
    assert verdict(4, True) == "ok"
    assert verdict(5, False) == "WATCH"
    assert verdict(5, True) == "ACT NOW"


def test_another_limit():
    assert verdict(3, False, limit=3) == "WATCH"
    assert verdict(9, True, limit=10) == "ok"


def test_impossible_number_is_refused():
    with pytest.raises(ValueError, match="-1"):
        verdict(-1, False)
