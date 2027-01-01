import pytest
from solution import depth, leads_to, missing, reading_order

# The papers of the seven summaries (the scaling summary covers two), with links a reader could defend.
# Your own links may differ.
SEVEN = {
    "transformer": {"year": 2017, "builds_on": []},
    "scaling laws": {"year": 2020, "builds_on": ["transformer"]},
    "gpt-3": {"year": 2020, "builds_on": ["transformer", "scaling laws"]},
    "chain of thought": {"year": 2022, "builds_on": ["gpt-3"]},
    "chinchilla": {"year": 2022, "builds_on": ["scaling laws"]},
    "instructgpt": {"year": 2022, "builds_on": ["gpt-3"]},
    "dpo": {"year": 2023, "builds_on": ["instructgpt"]},
    "pagedattention": {"year": 2023, "builds_on": ["transformer"]},
}


def test_the_seven_papers():
    assert reading_order(SEVEN) == ["transformer", "scaling laws", "gpt-3", "chain of thought", "chinchilla",
                                    "instructgpt", "dpo", "pagedattention"]


def test_prerequisites_come_first_even_when_younger():
    papers = {"old but later": {"year": 2015, "builds_on": ["new"]}, "new": {"year": 2020, "builds_on": []}}
    assert reading_order(papers) == ["new", "old but later"]


def test_missing_and_circles():
    gap = {"a": {"year": 2020, "builds_on": ["ghost", "b"]}, "b": {"year": 2019, "builds_on": ["ghost 2"]}}
    assert missing(gap) == ["ghost", "ghost 2"] and missing(SEVEN) == []
    with pytest.raises(ValueError):
        reading_order(gap)
    circle = {"a": {"year": 2021, "builds_on": ["b"]}, "b": {"year": 2021, "builds_on": ["a"]}}
    with pytest.raises(ValueError):
        reading_order(circle)


def test_depth():
    assert depth(SEVEN, "transformer") == 0
    assert depth(SEVEN, "gpt-3") == 2
    assert depth(SEVEN, "dpo") == 4


def test_leads_to():
    assert leads_to(SEVEN, "instructgpt") == ["dpo"]
    assert leads_to(SEVEN, "scaling laws") == ["chain of thought", "chinchilla", "dpo", "gpt-3", "instructgpt"]
    assert leads_to(SEVEN, "transformer") == sorted(set(SEVEN) - {"transformer"})
    assert leads_to(SEVEN, "pagedattention") == []
