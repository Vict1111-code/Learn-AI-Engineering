import pytest
from solution import record, trick

GOOD = {"sha256": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad", "issued": "2026-07-31", "course": "Web development", "name": "Ada Obi", "id": "BSA-2026-0114"}


def test_the_trick_works():
    a, b = trick()
    assert len(a) == len(b) == 3 and a != b
    assert all(isinstance(part, str) and part.strip() for part in (*a, *b))
    assert "".join(a) == "".join(b)


def test_exactly_these_bytes_whatever_the_order_of_the_dictionary():
    assert record(GOOD) == b"certificate-v1\nBSA-2026-0114\nAda Obi\nWeb development\n2026-07-31\nba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad\n"


def test_names_from_everywhere():
    assert "\nỌlámidé Ògúnlànà\n".encode() in record({**GOOD, "name": "Ọlámidé Ògúnlànà"})


@pytest.mark.parametrize("field, value", [
    ("id", ""), ("id", "A" * 41), ("id", "A 1"), ("id", "A-1\n"), ("id", "A_1"), ("id", "É1"),
    ("name", ""), ("name", " Ada"), ("name", "Ada "), ("name", "Ada\nMaster of Medicine"), ("name", "Ada\u202eibO"),
    ("course", ""), ("course", "Web\r"), ("course", "\tWeb"),
    ("issued", "2026-02-30"), ("issued", "31/07/2026"), ("issued", "20260731"), ("issued", "2026-7-31"), ("issued", "2026-07-31\n"), ("issued", "٢٠٢٦-07-31"),
    ("sha256", ""), ("sha256", GOOD["sha256"].upper()), ("sha256", GOOD["sha256"][1:]), ("sha256", GOOD["sha256"] + "\n"),
])
def test_not_allowed(field, value):
    with pytest.raises(ValueError, match=field):
        record({**GOOD, field: value})


def test_limits_that_are_allowed():
    record({**GOOD, "id": "A" * 40})
    record({**GOOD, "issued": "2028-02-29"})
