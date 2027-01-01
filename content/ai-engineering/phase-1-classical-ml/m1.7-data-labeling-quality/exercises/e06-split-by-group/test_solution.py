import random

import pytest
from solution import group_split, leaks, hash_side


def plants(seed=0, n_plants=40):
    r = random.Random(seed)
    groups = []
    for p in range(n_plants):
        groups += [f"plant-{p:02d}"] * r.randint(3, 12)     # up to twelve photos of each plant
    return groups


def test_every_row_once_and_no_group_on_both_sides():
    g = plants()
    train, test = group_split(g, 0.25, seed=1)
    assert sorted(train + test) == list(range(len(g)))
    assert train == sorted(train) and test == sorted(test)
    assert leaks(g, train, test) == []


def test_the_test_share_is_reached_with_whole_groups():
    g = plants()
    train, test = group_split(g, 0.25, seed=1)
    assert len(test) >= 0.25 * len(g)
    assert len(test) < 0.25 * len(g) + 12                       # at most one group too many


def test_the_same_seed_gives_the_same_split_and_another_seed_another():
    g = plants()
    assert group_split(g, 0.3, seed=5) == group_split(g, 0.3, seed=5)
    assert group_split(g, 0.3, seed=5) != group_split(g, 0.3, seed=6)
    with pytest.raises(ValueError):
        group_split(g, 1.0)


def test_leaks_names_the_groups_on_both_sides():
    g = ["a", "a", "b", "b", "c"]
    assert leaks(g, [0, 2, 4], [1, 3]) == ["a", "b"]
    assert leaks(g, [0, 1], [2, 3, 4]) == []


def test_hash_side_is_stable_and_about_the_right_size():
    assert hash_side("customer-17", 20) == hash_side("customer-17", 20)
    assert hash_side(17, 20) == hash_side("17", 20)
    sides = [hash_side(f"customer-{i}", 20) for i in range(5000)]
    assert 0.17 < sides.count("test") / 5000 < 0.23
    assert hash_side("x", 0) == "train" and hash_side("x", 100) == "test"
    with pytest.raises(ValueError):
        hash_side("x", 101)


def test_a_key_only_moves_to_test_when_the_percent_grows():
    keys = [f"k{i}" for i in range(500)]
    small = {k for k in keys if hash_side(k, 10) == "test"}
    large = {k for k in keys if hash_side(k, 30) == "test"}
    assert small <= large
