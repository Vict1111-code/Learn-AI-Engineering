import pytest
from solution import lookalikes, same, to_bytes

MUSA = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
THIEF = "0xf39f000000000000000000000000000000002266"


@pytest.mark.parametrize("text", ["416461", "0x416461", "0X416461", "41 64 61", "41:64:61", " 0x41\n64\t61 ", "0 x416461"])
def test_all_ways_to_write_ada(text):
    assert to_bytes(text) == b"Ada"


def test_a_leading_zero_byte_is_kept():
    assert to_bytes("0x000a") == b"\x00\x0a"


@pytest.mark.parametrize("text", ["", "0x", "   ", "4", "0xabc", "0xZZ", "O0", "41-64", "41 64 6l"])
def test_everything_else_is_an_error(text):
    with pytest.raises(ValueError):
        to_bytes(text)


def test_same():
    assert same(MUSA, "f39fd6e51aad88f6f4ce \n 6ab8827279cfffb92266")
    assert not same(MUSA, THIEF)
    assert not same("0x0a", "0x000a")       # the same number, but not the same bytes


def test_the_thief_is_found_and_the_friend_is_not():
    contacts = {"Musa": MUSA, "Ada": "0x1111d6e51aad88F6F4ce6aB8827279cffFb92266", "Bola": MUSA.lower()}
    assert lookalikes(contacts, THIEF) == ["Bola", "Musa"]
    assert lookalikes(contacts, MUSA.upper().replace("0X", "0x")) == []


def test_both_ends_must_look_the_same():
    assert lookalikes({"Musa": MUSA}, "0xf39f000000000000000000000000000000009999") == []
    assert lookalikes({"Musa": MUSA}, "0x0000000000000000000000000000000000002266") == []
