import pytest
from solution import seconds_to_final, status, take_back

L, S, F = 26_401_200, 26_401_168, 26_401_136
CHAIN = {"latest": L, "safe": S, "finalized": F,
         "hashes": {26_400_300: "0xaa", F: "0xbb", F + 1: "0xcc", S: "0xdd", S + 1: "0xee", L: "0xff", 26_401_000: "0x12"}}


@pytest.mark.parametrize("number, h, want", [
    (26_400_300, "0xaa", "final"), (F, "0xBB", "final"), (F + 1, "0xcc", "safe"), (S, "0xdd", "safe"),
    (S + 1, "0xee", "latest"), (L, "0xff", "latest"), (L + 1, "0x01", "ahead"),
    (26_401_000, "0x99", "gone"), (26_400_301, "0xaa", "gone"),
])
def test_status(number, h, want):
    assert status(number, h, CHAIN) == want


@pytest.mark.parametrize("number, seconds", [(F - 5, 0), (F, 0), (F + 1, 384), (F + 32, 384), (F + 33, 768), (L, 384 * 2)])
def test_how_long_to_wait(number, seconds):
    assert seconds_to_final(number, CHAIN) == seconds


def test_take_back_what_is_gone():
    credited = [("A-3", 26_401_000, "0x99"), ("A-1", 26_400_300, "0xaa"), ("A-2", 26_400_301, "0x77"), ("A-4", F + 1, "0xcc")]
    assert take_back(credited, CHAIN) == ["A-2", "A-3"]


def test_nothing_to_take_back():
    assert take_back([], CHAIN) == []
