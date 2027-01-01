from solution import luhn_ok, mask_cards, pseudonym, scrub_record

KEY = "rotate-me-every-quarter"


def test_pseudonym_is_stable_and_keyed():
    a = pseudonym("C-1042", KEY)
    assert a == pseudonym("C-1042", KEY)
    assert a.startswith("u_") and len(a) == 12
    assert a != pseudonym("C-1043", KEY)
    assert a != pseudonym("C-1042", "another-key")
    assert pseudonym("C-1042", KEY) == "u_" + __import__("hmac").new(
        KEY.encode(), b"C-1042", "sha256").hexdigest()[:10]


def test_luhn():
    assert luhn_ok("4111111111111111")
    assert luhn_ok("5555555555554444")
    assert not luhn_ok("4111111111111112")
    assert not luhn_ok("4111-1111")


def test_mask_cards_with_separators():
    text, n = mask_cards("My card 4111 1111 1111 1111 was charged twice, and 5555-5555-5555-4444 too.")
    assert text == "My card [CARD ****1111] was charged twice, and [CARD ****4444] too."
    assert n == 2


def test_mask_cards_keeps_ids_that_are_not_cards():
    text = "Order 4111111111111112 and tracking 1234567890123 arrived; call 08031234567."
    assert mask_cards(text) == (text, 0)


def test_scrub_record():
    rec = {"user_id": "C-1042", "email": "ada@example.com", "phone": "0803 123 4567",
           "order_id": "K-48213", "text": "Refund to 4111111111111111 please"}
    out = scrub_record(rec, KEY)
    assert out == {"user_id": pseudonym("C-1042", KEY), "order_id": "K-48213",
                   "text": "Refund to [CARD ****1111] please"}
    assert rec["email"] == "ada@example.com"
