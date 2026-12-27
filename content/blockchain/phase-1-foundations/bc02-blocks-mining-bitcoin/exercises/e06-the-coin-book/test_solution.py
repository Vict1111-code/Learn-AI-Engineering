import copy

import pytest
from solution import apply


@pytest.fixture
def book():
    return {"unspent": {("aa", 0): {"to": "musa", "value": 80_000_000, "height": 10, "coinbase": False},
                        ("aa", 1): {"to": "musa", "value": 5_000, "height": 10, "coinbase": False},
                        ("cb", 0): {"to": "pool", "value": 312_500_000, "height": 200, "coinbase": True}},
            "spent": {("old", 0)}}


def pay(*points, owner="musa", outputs=((("shop", 50_000_000)), ("musa", 29_990_000))):
    return {"inputs": [{"txid": t, "index": i, "owner": owner} for t, i in points],
            "outputs": [{"to": to, "value": v} for to, v in outputs]}


def test_a_normal_payment_with_change(book):
    fee = apply(book, pay(("aa", 0)), "bb", 250)
    assert fee == 10_000
    assert ("aa", 0) not in book["unspent"] and ("aa", 0) in book["spent"]
    assert book["unspent"][("bb", 0)] == {"to": "shop", "value": 50_000_000, "height": 250, "coinbase": False}
    assert book["unspent"][("bb", 1)]["value"] == 29_990_000


def test_two_inputs_add_up(book):
    assert apply(book, pay(("aa", 0), ("aa", 1), outputs=[("shop", 80_005_000)]), "bb", 250) == 0


@pytest.mark.parametrize("tx, word", [
    (pay(outputs=[("shop", 1)]), "no-inputs"),
    (pay(("aa", 0), outputs=[("shop", 0)]), "bad-value"),
    (pay(("aa", 0), outputs=[("shop", -5)]), "bad-value"),
    (pay(("aa", 0), outputs=[("shop", 0.5)]), "bad-value"),
    (pay(("aa", 0), outputs=[("shop", True)]), "bad-value"),
    (pay(("old", 0), outputs=[("shop", 1)]), "double-spend"),
    (pay(("aa", 0), ("aa", 0), outputs=[("shop", 1)]), "double-spend"),
    (pay(("zz", 0), outputs=[("shop", 1)]), "missing-input"),
    (pay(("aa", 2), outputs=[("shop", 1)]), "missing-input"),
    (pay(("aa", 0), owner="thief", outputs=[("thief", 1)]), "wrong-owner"),
    (pay(("aa", 0), outputs=[("shop", 80_000_001)]), "overspend"),
])
def test_refused(book, tx, word):
    before = copy.deepcopy(book)
    with pytest.raises(ValueError, match=word):
        apply(book, tx, "bb", 250)
    assert book == before, "a refused payment must not change the book"


def test_nothing_changes_when_the_second_input_is_bad(book):
    before = copy.deepcopy(book)
    with pytest.raises(ValueError, match="missing-input"):
        apply(book, pay(("aa", 0), ("zz", 0), outputs=[("shop", 1)]), "bb", 250)
    assert book == before


def test_a_young_reward(book):
    tx = pay(("cb", 0), owner="pool", outputs=[("shop", 1)])
    with pytest.raises(ValueError, match="immature-coinbase"):
        apply(book, tx, "bb", 299)
    assert apply(book, tx, "bb", 300) == 312_499_999


def test_another_maturity(book):
    assert apply(book, pay(("cb", 0), owner="pool", outputs=[("shop", 1)]), "bb", 205, maturity=5) == 312_499_999


def test_spent_now_means_spent_later(book):
    apply(book, pay(("aa", 0)), "bb", 250)
    with pytest.raises(ValueError, match="double-spend"):
        apply(book, pay(("aa", 0)), "cc", 251)
