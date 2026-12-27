import pytest
from solution import judge, poisoned, with_check

# From the document EIP-55, and the first test account of Foundry
OFFICIAL = [
    "0x5aAeb6053F3E94C9b9A09f33669435E7Ef1BeAed",
    "0xfB6916095ca1df60bB79Ce92cE3Ea74c37c5d359",
    "0xdbF03B407c01E7cD3CBea99509d93f8DDDC8C6FB",
    "0xD1220A0cf47c7B9Be7A2E6BA89F429762e7b9aDb",
    "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",
]
SUPPLIER, THIEF = OFFICIAL[4], "0xf39F00000000000000000000000000000000" + "2266"


@pytest.mark.parametrize("address", OFFICIAL)
def test_official_addresses(address):
    assert with_check(address.lower()) == address
    assert with_check("0x" + address[2:].upper()) == address
    assert judge(address) == "fits"


@pytest.mark.parametrize("address", ["", "0x", SUPPLIER[2:], SUPPLIER[:-1], SUPPLIER + "0", SUPPLIER[:-1] + "g", SUPPLIER + "\n", "Musa"])
def test_not_an_address(address):
    assert judge(address) == "not an address"


def test_no_check():
    assert judge(SUPPLIER.lower()) == judge("0x" + SUPPLIER[2:].upper()) == judge("0x" + "1" * 40) == "no check"


def test_one_wrong_character_or_one_wrong_capital_letter():
    assert judge(SUPPLIER.replace("51", "57")) == "typing mistake"
    assert judge(SUPPLIER.replace("Fd6", "fd6")) == "typing mistake"
    assert judge(SUPPLIER.replace("F4ce", "4Fce")) == "typing mistake"      # two characters changed places


def test_poisoned_history():
    contacts = {"Supplier": SUPPLIER, "Landlord": OFFICIAL[0]}
    assert len(THIEF) == 42
    assert poisoned(contacts, [SUPPLIER, THIEF, OFFICIAL[1], SUPPLIER.lower(), OFFICIAL[0]]) == [(THIEF, "Supplier")]


def test_the_thief_uses_perfect_capital_letters():
    perfect = with_check(THIEF)
    assert judge(perfect) == "fits" or judge(perfect) == "no check"
    assert poisoned({"Supplier": SUPPLIER}, [perfect]) == [(perfect, "Supplier")]


def test_only_one_end_is_not_enough():
    assert poisoned({"S": SUPPLIER}, ["0xf39f" + "0" * 36, "0x" + "0" * 36 + "2266"]) == []


def test_quiet_history():
    assert poisoned({}, [THIEF]) == poisoned({"S": SUPPLIER}, []) == []
