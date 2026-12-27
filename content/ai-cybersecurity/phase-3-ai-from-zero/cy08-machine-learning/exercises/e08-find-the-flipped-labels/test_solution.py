import pytest
from solution import flipped


def test_finds_disagreements():
    assert flipped([0, 0, 0, 1, 1, 1], [0, 1, 0, 1, 1, 0]) == [1, 5]


def test_none_flipped():
    assert flipped([0, 1, 0, 1], [0, 1, 0, 1]) == []


def test_not_just_the_ones():
    # received has 1s at 0 and 2, but only index 2 disagrees with trusted
    assert flipped([1, 0, 0], [1, 0, 1]) == [2]


def test_length_mismatch():
    with pytest.raises(ValueError):
        flipped([0, 1], [0, 1, 0])
