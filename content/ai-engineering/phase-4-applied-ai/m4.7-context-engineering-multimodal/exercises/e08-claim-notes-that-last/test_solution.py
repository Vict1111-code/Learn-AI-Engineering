import copy

import pytest
from solution import render, update_notes


def fact(key, value, turn, pinned=False):
    return {"key": key, "value": value, "turn": turn, "pinned": pinned}


def test_new_facts_are_added_and_input_is_not_changed():
    start = {"order_id": {"value": "A-1001", "turn": 1, "pinned": True}}
    before = copy.deepcopy(start)
    notes, dropped = update_notes(start, [fact("price", "15,800 naira", 2)], max_items=5)
    assert start == before and dropped == []
    assert notes["price"] == {"value": "15,800 naira", "turn": 2, "pinned": False}


def test_a_correction_wins_but_an_old_fact_does_not():
    notes, _ = update_notes({}, [fact("price", "15,800 naira", 2), fact("price", "18,500 naira", 9)], 5)
    assert notes["price"]["value"] == "18,500 naira" and notes["price"]["turn"] == 9
    again, _ = update_notes(notes, [fact("price", "15,800 naira", 2)], 5)       # a retry re-reads message 2
    assert again["price"]["value"] == "18,500 naira"
    same_turn, _ = update_notes(notes, [fact("price", "18,000 naira", 9)], 5)
    assert same_turn["price"]["value"] == "18,000 naira"


def test_pins_stick():
    notes, _ = update_notes({}, [fact("order_id", "A-1001", 1, pinned=True), fact("order_id", "A-1001", 4)], 5)
    assert notes["order_id"]["pinned"] is True and notes["order_id"]["turn"] == 4
    old_pin, _ = update_notes({"x": {"value": "new", "turn": 8, "pinned": False}}, [fact("x", "old", 3, pinned=True)], 5)
    assert old_pin["x"] == {"value": "new", "turn": 8, "pinned": True}


def test_oldest_unpinned_are_dropped_first():
    facts = [fact("order_id", "A-1001", 1, pinned=True), fact("item", "blender", 1), fact("courier", "Swift", 2),
             fact("channel", "email", 2), fact("price", "18,500 naira", 3), fact("customer_asks", "refund", 5)]
    notes, dropped = update_notes({}, facts, max_items=3)
    assert dropped == ["item", "channel", "courier"]                  # turn 1, then turn 2 in key order
    assert sorted(notes) == ["customer_asks", "order_id", "price"]


def test_too_many_pins():
    with pytest.raises(ValueError):
        update_notes({}, [fact("a", 1, 1, True), fact("b", 2, 1, True)], max_items=1)
    notes, dropped = update_notes({}, [fact("a", 1, 1, True), fact("b", 2, 1, True)], max_items=2)
    assert dropped == [] and len(notes) == 2


def test_render():
    notes = {"price": {"value": "18,500 naira", "turn": 9, "pinned": False},
             "order_id": {"value": "A-1001", "turn": 1, "pinned": True},
             "delivery_date": {"value": "14 Dec", "turn": 1, "pinned": True},
             "customer_asks": {"value": "refund to card", "turn": 12, "pinned": False}}
    assert render(notes) == ("Claim notes:\n"
                             "- delivery_date: 14 Dec (turn 1) [pinned]\n"
                             "- order_id: A-1001 (turn 1) [pinned]\n"
                             "- customer_asks: refund to card (turn 12)\n"
                             "- price: 18,500 naira (turn 9)")
    assert render({}) == "Claim notes: none"
