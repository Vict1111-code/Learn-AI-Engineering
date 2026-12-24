import copy

import pytest
from solution import best_next, only_one_wall, still_open

CHAINS = {
    "old web server": ["hole in a program", "file that everybody may change", "copy the data"],
    "stolen password": ["password alone", "administrator for everything", "copy the data"],
    "lost laptop": ["readable disk", "copy the data"],
    "red page": ["password alone", "backup always connected"],
}
PROTECTIONS = {
    "updates": {"hole in a program"},
    "second factor": {"password alone"},
    "disk encryption": {"readable disk"},
    "fewer rights": {"file that everybody may change", "administrator for everything"},
    "camera": {"thief in the building"},
    "offline backup": {"backup always connected"},
}


def test_nothing_is_stopped_without_protection():
    assert still_open(CHAINS, PROTECTIONS, []) == sorted(CHAINS)


@pytest.mark.parametrize("have, expected", [
    (["updates"], ["lost laptop", "red page", "stolen password"]),
    (["second factor"], ["lost laptop", "old web server"]),
    (["fewer rights", "offline backup"], ["lost laptop"]),
    (["fewer rights", "offline backup", "disk encryption"], []),
    (["camera"], ["lost laptop", "old web server", "red page", "stolen password"]),
])
def test_one_broken_link_is_enough(have, expected):
    assert still_open(CHAINS, PROTECTIONS, have) == expected


def test_a_poster_stops_nothing():
    assert still_open(CHAINS, PROTECTIONS, ["poster"]) == sorted(CHAINS)
    assert only_one_wall(CHAINS, PROTECTIONS, ["poster", "updates"]) == {"old web server": "updates"}


def test_only_one_wall():
    have = {"updates", "fewer rights", "second factor"}
    assert only_one_wall(CHAINS, PROTECTIONS, have) == {"red page": "second factor"}
    assert only_one_wall(CHAINS, PROTECTIONS, []) == {}


def test_the_same_wall_twice_is_one_wall():
    assert only_one_wall(CHAINS, PROTECTIONS, ["updates", "updates"]) == {"old web server": "updates"}


def test_best_next_counts_only_open_chains():
    assert best_next(CHAINS, PROTECTIONS, []) == "fewer rights"              # two, and so has the second factor
    assert best_next(CHAINS, PROTECTIONS, ["second factor"]) == "disk encryption"
    assert best_next(CHAINS, PROTECTIONS, ["fewer rights"]) == "disk encryption"


def test_many_steps_are_not_many_chains():
    chains = {"a": ["x1", "x2", "x3"], "b": ["y"], "c": ["y"]}
    assert best_next(chains, {"looks strong": {"x1", "x2", "x3", "x4"}, "strong": {"y"}}, []) == "strong"


def test_none_if_nothing_helps():
    assert best_next(CHAINS, PROTECTIONS, ["fewer rights", "offline backup", "disk encryption"]) is None
    assert best_next({"a": ["z"]}, PROTECTIONS, []) is None
    assert best_next({}, {}, []) is None


def test_the_data_is_not_changed():
    chains, protections, have = copy.deepcopy(CHAINS), copy.deepcopy(PROTECTIONS), ["updates"]
    still_open(chains, protections, have), only_one_wall(chains, protections, have), best_next(chains, protections, have)
    assert (chains, protections, have) == (CHAINS, PROTECTIONS, ["updates"])
