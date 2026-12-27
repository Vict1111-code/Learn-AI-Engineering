import pytest
from solution import TRANSFER, call_data, read_transfer, word_address, word_uint

A = "0xAb5801a7D398351b8bE11C439e05C5B3259aeC9B"
B = "0x4B0897b0513fdC7C541B6d9D7E929C4e5364D2dB"


def log(*topics, data="0x" + f"{25_000_000:064x}"):
    return {"address": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48", "topics": list(topics), "data": data}


def test_words():
    assert word_address(A) == "000000000000000000000000ab5801a7d398351b8be11c439e05c5b3259aec9b"
    assert word_uint(25_000_000) == "00000000000000000000000000000000000000000000000000000000017d7840"
    assert word_uint(0) == "0" * 64 and word_uint(2**256 - 1) == "f" * 64


@pytest.mark.parametrize("bad", [-1, 2**256, 1.5, "5", True])
def test_not_a_uint256(bad):
    with pytest.raises(ValueError):
        word_uint(bad)


@pytest.mark.parametrize("bad", ["0x1234", A[2:], A + "00", "0xZZ5801a7D398351b8bE11C439e05C5B3259aeC9B", 42])
def test_not_an_address(bad):
    with pytest.raises(ValueError):
        word_address(bad)


def test_ask_for_a_balance():
    assert call_data("0x70a08231", word_address(A)) == "0x70a08231000000000000000000000000ab5801a7d398351b8be11c439e05c5b3259aec9b"


def test_send_25_usdc():
    data = call_data("0xa9059cbb", word_address(B), word_uint(25_000_000))
    assert len(data) == 2 + 8 + 128 and data.endswith("017d7840")


def test_read_a_payment():
    sender, receiver, amount = read_transfer(log(TRANSFER, "0x" + word_address(A), "0x" + word_address(B)))
    assert (sender, receiver, amount) == (A.lower(), B.lower(), 25_000_000)


def test_upper_case_hex_is_fine():
    assert read_transfer(log(TRANSFER.upper().replace("0X", "0x"), "0x" + word_address(A).upper(), "0x" + word_address(B)))[0] == A.lower()


@pytest.mark.parametrize("make", [
    lambda: log("0x" + "8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925", "0x" + word_address(A), "0x" + word_address(B)),
    lambda: log(TRANSFER, "0x" + word_address(A)),
    lambda: log(TRANSFER, "0x" + word_address(A), "0x" + word_address(B), "0x" + "0" * 64),
    lambda: log(TRANSFER, "0x" + "ff" + word_address(A)[2:], "0x" + word_address(B)),
    lambda: log(TRANSFER, "0x" + word_address(A), "0x" + word_address(B), data="0x"),
    lambda: log(TRANSFER, "0x" + word_address(A), "0x" + word_address(B), data="0x" + "0" * 128),
])
def test_refuse_what_is_not_a_plain_transfer(make):
    with pytest.raises(ValueError):
        read_transfer(make())
