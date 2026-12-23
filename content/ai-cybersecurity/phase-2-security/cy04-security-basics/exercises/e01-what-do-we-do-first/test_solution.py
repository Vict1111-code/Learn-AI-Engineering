import copy

import pytest
from solution import rank


def risk(name="x", likelihood=3, impact=3, why="it happened last year"):
    return {"name": name, "likelihood": likelihood, "impact": impact, "why": why}


def test_order_and_fields():
    got = rank([risk("pen", 5, 1), risk("laptop", 3, 4), risk("ransomware", 3, 5)])
    assert got == [{"name": "ransomware", "score": 15, "band": "now"}, {"name": "laptop", "score": 12, "band": "plan"}, {"name": "pen", "score": 5, "band": "watch"}]


@pytest.mark.parametrize("likelihood,impact,band", [
    (3, 5, "now"), (5, 3, "now"), (4, 4, "now"), (5, 5, "now"), (3, 4, "plan"), (2, 4, "plan"), (4, 2, "plan"),
    (3, 2, "watch"), (1, 4, "watch"), (5, 1, "watch"), (1, 1, "watch"), (1, 5, "plan"), (2, 5, "plan"),
])
def test_bands(likelihood, impact, band):
    assert rank([risk("a", likelihood, impact)])[0]["band"] == band


def test_equal_scores_higher_impact_first_then_name():
    got = rank([risk("c", 4, 3), risk("b", 3, 4), risk("a", 3, 4), risk("d", 4, 3)])
    assert [r["name"] for r in got] == ["a", "b", "c", "d"]


def test_nothing():
    assert rank([]) == []


@pytest.mark.parametrize("bad", [0, 6, -1, 2.5, "3", None, True])
@pytest.mark.parametrize("side", ["likelihood", "impact"])
def test_bad_numbers(side, bad):
    with pytest.raises(ValueError, match="stolen laptop"):
        rank([risk(), risk("stolen laptop", **{side: bad})])


def test_missing_number():
    r = risk("stolen laptop")
    del r["impact"]
    with pytest.raises(ValueError, match="stolen laptop"):
        rank([r])


@pytest.mark.parametrize("why", ["", "   ", None])
def test_no_reason_no_number(why):
    with pytest.raises(ValueError, match="stolen laptop"):
        rank([risk("stolen laptop", why=why)])


def test_the_original_is_not_changed():
    given = [risk("a", 1, 1), risk("b", 5, 5)]
    before = copy.deepcopy(given)
    rank(given)
    assert given == before
