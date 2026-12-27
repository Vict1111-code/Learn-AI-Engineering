import json

import pytest
from pydantic import ValidationError
from solution import SYSTEM, Ticket, extract_json, get_ticket, parse_ticket, repair_message, run_batch

GOOD = {"category": "delivery", "urgency": 3, "summary": "Parcel late", "order_id": "ORD-123456"}


class FakeModel:
    """Makes the mistakes real models make. Input k (a message ending in "#k") gets behaviour k % 10."""

    def __init__(self):
        self.calls = []

    def __call__(self, messages):
        self.calls.append(messages)
        k = int(messages[1]["content"].rsplit("#", 1)[1])
        repairs = sum(1 for m in messages if m["role"] == "user" and m["content"].startswith("Your last reply"))
        kind = k % 10
        good = json.dumps({**GOOD, "summary": f"Case {k}"})
        if kind in (0, 1, 2, 3):
            return good
        if kind == 4:
            return f"```json\n{good}\n```"
        if kind == 5:
            return f"Sure! Here is the ticket:\n{good}\nLet me know if you need more."
        if kind == 6:   # an invented category, fixed when told
            return good if repairs else good.replace('"delivery"', '"shipping"')
        if kind == 7:   # urgency out of range, fixed when told
            return good if repairs else good.replace('"urgency": 3', '"urgency": 7')
        if kind == 8:   # forgets the summary, fixed only after two hints
            return good if repairs >= 2 else json.dumps({k2: v for k2, v in GOOD.items() if k2 != "summary"})
        return "I am sorry, I cannot help with that."   # kind 9: never valid


def test_ticket_rules():
    assert Ticket(**GOOD).urgency == 3 and Ticket(**{**GOOD, "order_id": None}).order_id is None
    for bad in ({"category": "shipping"}, {"urgency": 0}, {"urgency": 6}, {"summary": ""}, {"summary": "x" * 121},
                {"order_id": "ORD-12345"}, {"order_id": "123456"}):
        with pytest.raises(ValidationError):
            Ticket(**{**GOOD, **bad})


def test_extract_json():
    raw = json.dumps(GOOD)
    assert extract_json(raw) == raw
    assert json.loads(extract_json(f"```json\n{raw}\n```")) == GOOD
    assert json.loads(extract_json(f"```\n{raw}\n```")) == GOOD
    assert json.loads(extract_json(f"Here you go: {raw} Thanks!")) == GOOD
    with pytest.raises(ValueError):
        extract_json("No JSON here.")


def test_parse_ticket():
    assert parse_ticket(f"```json\n{json.dumps(GOOD)}\n```") == Ticket(**GOOD)
    with pytest.raises(ValidationError):
        parse_ticket(json.dumps({**GOOD, "urgency": "very"}))


def test_repair_message_names_the_field():
    try:
        parse_ticket(json.dumps({**GOOD, "urgency": 7, "category": "shipping"}))
    except ValidationError as e:
        msg = repair_message(e)
    lines = msg.splitlines()
    assert lines[0] == "Your last reply was not valid." and lines[-1] == "Reply with only the corrected JSON object."
    assert any(l.startswith("- category: ") for l in lines) and any(l.startswith("- urgency: ") and "5" in l for l in lines)
    try:
        parse_ticket("nothing")
    except ValueError as e:
        assert repair_message(e).splitlines()[1] == "- no JSON object found"


def test_get_ticket_sends_the_error_back():
    model = FakeModel()
    ticket, calls = get_ticket(model, "My parcel is late #7")
    assert ticket.urgency == 3 and calls == 2
    second = model.calls[1]
    assert second[0] == {"role": "system", "content": SYSTEM} and [m["role"] for m in second] == ["system", "user", "assistant", "user"]
    assert '"urgency": 7' in second[2]["content"] and "urgency" in second[3]["content"]


def test_limits():
    assert get_ticket(FakeModel(), "x #8")[1] == 3 and get_ticket(FakeModel(), "x #8")[0] is not None
    assert get_ticket(FakeModel(), "x #8", max_repairs=1) == (None, 2)
    assert get_ticket(FakeModel(), "x #9") == (None, 3)
    assert get_ticket(FakeModel(), "x #9", max_repairs=0) == (None, 1)


def test_batch_of_fifty():
    msgs = [f"Customer message #{k}" for k in range(50)]
    model = FakeModel()
    assert run_batch(model, msgs) == {"first_try": 30, "after_repair": 15, "failed": 5, "calls": 30 + 10 * 2 + 5 * 3 + 5 * 3}
    assert len(model.calls) == 80
