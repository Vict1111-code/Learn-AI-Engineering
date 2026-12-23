import hashlib

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from solution import judge, message, sort_all

ACADEMY = Ed25519PrivateKey.from_private_bytes(b"a" * 32)
SECOND = Ed25519PrivateKey.from_private_bytes(b"b" * 32)
SUNDAY = Ed25519PrivateKey.from_private_bytes(b"s" * 32)


def public(k):
    return k.public_key().public_bytes_raw().hex()


TRUSTED = {public(ACADEMY), public(SECOND)}


def make(n, key=ACADEMY, pdf=None):
    pdf = pdf or f"certificate {n}, grade C".encode()
    cert = {"id": f"BSA-{n}", "pdf": pdf, "sha256": hashlib.sha256(pdf).hexdigest(), "key": public(key)}
    return {**cert, "signature": key.sign(message(cert)).hex()}


def test_genuine_from_every_trusted_key():
    assert judge(make(1), TRUSTED) == judge(make(2, SECOND), TRUSTED) == "genuine"


def test_another_pdf():
    assert judge({**make(1), "pdf": b"certificate 1, grade A"}, TRUSTED) == "edited"


def test_another_pdf_and_its_fingerprint():
    pdf = b"certificate 1, grade A"
    assert judge({**make(1), "pdf": pdf, "sha256": hashlib.sha256(pdf).hexdigest()}, TRUSTED) == "edited"


def test_another_id():
    assert judge({**make(1), "id": "BSA-2"}, TRUSTED) == "edited"


def test_a_valid_signature_of_the_wrong_person():
    assert judge(make(1, SUNDAY), TRUSTED) == "unknown signer"


def test_unknown_comes_before_edited():
    assert judge({**make(1, SUNDAY), "pdf": b"goat"}, TRUSTED) == "unknown signer"


def test_sunday_writes_the_name_of_the_academy():
    assert judge({**make(1, SUNDAY), "key": public(ACADEMY)}, TRUSTED) == "edited"


def test_two_trusted_keys_are_not_the_same_key():
    assert judge({**make(1), "key": public(SECOND)}, TRUSTED) == "edited"


@pytest.mark.parametrize("signature", ["", "goat", "00" * 64])
def test_nonsense_as_a_signature(signature):
    assert judge({**make(1), "signature": signature}, TRUSTED) == "edited"


def test_capital_letters_in_the_key():
    cert = make(1)
    assert judge({**cert, "key": cert["key"].upper()}, TRUSTED) == "genuine"


def test_nobody_is_trusted():
    assert judge(make(1), set()) == "unknown signer"


def test_twenty():
    certs = [make(n) for n in range(20)]
    for n in (3, 11):
        certs[n]["pdf"] += b"+"
    for n in (5, 6, 19):
        certs[n] = make(n, SUNDAY)
    result = sort_all(certs, TRUSTED)
    assert result["edited"] == ["BSA-3", "BSA-11"]
    assert result["unknown signer"] == ["BSA-5", "BSA-6", "BSA-19"]
    assert len(result["genuine"]) == 15 and result["genuine"][:3] == ["BSA-0", "BSA-1", "BSA-2"]


def test_no_certificates():
    assert sort_all([], TRUSTED) == {"genuine": [], "edited": [], "unknown signer": []}
