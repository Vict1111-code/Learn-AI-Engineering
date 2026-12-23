import pytest
from solution import check, public_key, sign

# RFC 8032, section 7.1, test 2
SEED = bytes.fromhex("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb")
PUBLIC = "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c"
SIGNATURE = "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"
MESSAGE = b"certificate-v1\nBSA-2026-0114\nAda Obi\n"


def test_the_same_as_the_rest_of_the_world():
    assert public_key(SEED) == PUBLIC
    assert sign(SEED, b"\x72") == SIGNATURE
    assert check(PUBLIC, b"\x72", SIGNATURE) is True


def test_there_and_back():
    assert check(public_key(b"a" * 32), MESSAGE, sign(b"a" * 32, MESSAGE)) is True


def test_every_changed_byte_of_the_message_is_noticed():
    signature = sign(SEED, MESSAGE)
    for i in range(len(MESSAGE)):
        changed = bytearray(MESSAGE)
        changed[i] ^= 1
        assert check(PUBLIC, bytes(changed), signature) is False


@pytest.mark.parametrize("i", [0, 1, 63, 64, 127])
def test_every_changed_character_of_the_signature_is_noticed(i):
    other = "1" if SIGNATURE[i] == "0" else "0"
    assert check(PUBLIC, b"\x72", SIGNATURE[:i] + other + SIGNATURE[i + 1:]) is False


def test_the_key_of_somebody_else():
    assert check(public_key(b"b" * 32), MESSAGE, sign(SEED, MESSAGE)) is False


@pytest.mark.parametrize("public, signature", [
    (PUBLIC, ""), (PUBLIC, SIGNATURE[:-2]), (PUBLIC, SIGNATURE + "00"), (PUBLIC, "not hex"), (PUBLIC, SIGNATURE[:-1]),
    ("", SIGNATURE), (PUBLIC[:-2], SIGNATURE), ("GENUINE", SIGNATURE),
])
def test_nonsense_from_outside_is_false_and_no_crash(public, signature):
    assert check(public, b"\x72", signature) is False
