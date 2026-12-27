import pytest
from solution import TRANSFER, official_usdc, sort_logs

USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
SHOP = "0x4B0897b0513fdC7C541B6d9D7E929C4e5364D2dB"
CUSTOMER = "0xab5801a7d398351b8be11c439e05c5b3259aec9b"
LOOKALIKE = "0xab58000000000000000000000000000059aec9b0"
COPY = "0x" + "c0" * 20


def w(a):
    return "0x" + "0" * 24 + a[2:].lower()


def t(contract, sender, receiver, amount, first=TRANSFER):
    return {"address": contract, "topics": [first, w(sender), w(receiver)], "data": "0x" + f"{amount:064x}"}


def test_the_official_addresses():
    assert official_usdc(1) == USDC.lower()
    assert official_usdc(11155111) == "0x1c7d4b196cb0c7b01d743fbc6116a902379c7238"


@pytest.mark.parametrize("chain", [56, 137, 0, 5])
def test_never_guess(chain):
    with pytest.raises(ValueError):
        official_usdc(chain)


def test_a_mixed_day():
    logs = [t(USDC, CUSTOMER, SHOP, 25_000_000), t(COPY, CUSTOMER, SHOP, 18_000_000), t(USDC, LOOKALIKE, SHOP, 0),
            t(USDC, CUSTOMER, "0x" + "11" * 20, 99_000_000), t(COPY, CUSTOMER, SHOP, 5),
            t(USDC, CUSTOMER, SHOP, 1, first="0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925"),
            t(USDC.upper().replace("0X", "0x"), CUSTOMER, SHOP.lower(), 7_250_000)]
    assert sort_logs(logs, 1, SHOP) == {"paid": [25_000_000, 7_250_000], "fake": [COPY], "dust": [LOOKALIKE]}


def test_dust_from_the_shop_side_too():
    assert sort_logs([t(USDC, SHOP, LOOKALIKE, 0)], 1, SHOP)["dust"] == [SHOP.lower()]


def test_mainnet_usdc_is_not_sepolia_usdc():
    assert sort_logs([t(USDC, CUSTOMER, SHOP, 25_000_000)], 11155111, SHOP) == {"paid": [], "fake": [USDC.lower()], "dust": []}


def test_payments_out_of_the_shop_are_not_payments_in():
    assert sort_logs([t(USDC, SHOP, CUSTOMER, 3_000_000)], 1, SHOP)["paid"] == []
