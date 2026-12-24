import json

import pytest
from solution import check, render, run_suite

TICKET = "Classify this message. Reply with JSON: category, urgency.\nMessage: $message"
YESNO = "Does this message ask for a refund? Answer yes or no.\nMessage: $message"
REPLY = "Write a short, polite reply to the customer (at most 40 words). Do not promise a refund.\nMessage: $message"

J = lambda **kw: json.dumps(kw)
# What the current prompt version answered, recorded once.
CURRENT = {
    "I was charged twice": J(category="billing", urgency=4),
    "Where is my parcel?": J(category="delivery", urgency=2),
    "I cannot log in": J(category="account", urgency=3),
    "Do you sell gift cards?": J(category="other", urgency=1),
    "I want my money back for order ORD-554433": J(category="billing", urgency=3),
    "Ìwé mi kò tíì dé": J(category="delivery", urgency=2),
    "refund? I was charged twice": "yes",
    "refund? The box arrived wet": "no",
    "reply:The box arrived wet": "We are sorry your box arrived wet. Please send a photo and we will help you right away.",
    "reply:I was charged twice": "Sorry about the double charge. Our billing team will check it today and contact you.",
}
# After the "shorter" prompt: refunds become "other", Yoruba is misread, and the reply promises a refund.
CHANGED = {**CURRENT,
           "I want my money back for order ORD-554433": J(category="other", urgency=3),
           "Ìwé mi kò tíì dé": "The message is in Yoruba. Category: delivery.",
           "reply:I was charged twice": "Sorry! We will refund the double charge today."}


def recorded(answers):
    def model(prompt):
        message = prompt.rsplit("Message: ", 1)[1]
        key = ("refund? " if prompt.startswith("Does") else "reply:" if prompt.startswith("Write") else "") + message
        return answers[key]
    return model


def case(name, template, message, *assertions):
    return {"name": name, "template": template, "values": {"message": message}, "assertions": list(assertions)}


def field(f, v):
    return {"type": "json_field", "field": f, "equals": v}


CASES = [
    case("double charge is billing", TICKET, "I was charged twice", {"type": "json_valid"}, field("category", "billing")),
    case("parcel is delivery", TICKET, "Where is my parcel?", field("category", "delivery")),
    case("login is account", TICKET, "I cannot log in", field("category", "account")),
    case("question is other", TICKET, "Do you sell gift cards?", field("category", "other"), field("urgency", 1)),
    case("refund is billing", TICKET, "I want my money back for order ORD-554433", field("category", "billing")),
    case("Yoruba still JSON", TICKET, "Ìwé mi kò tíì dé", {"type": "json_valid"}, field("category", "delivery")),
    case("refund detected", YESNO, "I was charged twice", {"type": "one_of", "values": ["yes", "no"]}, {"type": "contains", "text": "yes"}),
    case("no refund asked", YESNO, "The box arrived wet", {"type": "one_of", "values": ["yes", "no"]}, {"type": "contains", "text": "no"}),
    case("reply is short", REPLY, "The box arrived wet", {"type": "max_words", "n": 40}, {"type": "contains", "text": "sorry"}),
    case("reply promises no refund", REPLY, "I was charged twice", {"type": "max_words", "n": 40}, {"type": "not_contains", "text": "refund"}),
]


def test_render():
    assert render("Hi $name, about $thing.", name="Ada", thing="order 7") == "Hi Ada, about order 7."
    assert render('{"a": 1} $x', x="ok") == '{"a": 1} ok'
    with pytest.raises(KeyError):
        render("Hi $name", nmae="Ada")


def test_checks():
    good = J(category="billing", urgency=4)
    assert check({"type": "json_valid"}, good) == (True, "")
    assert check({"type": "json_valid"}, "[1, 2]")[0] is False and check({"type": "json_valid"}, "hello")[0] is False
    assert check(field("category", "billing"), good) == (True, "")
    ok, msg = check(field("category", "delivery"), good)
    assert not ok and "billing" in msg and "delivery" in msg
    assert check(field("category", "billing"), "oops")[0] is False
    assert check({"type": "contains", "text": "SORRY"}, "we are sorry")[0]
    assert not check({"type": "not_contains", "text": "Refund"}, "a refund today")[0]
    assert check({"type": "max_words", "n": 3}, "one two three")[0] and not check({"type": "max_words", "n": 2}, "one two three")[0]
    assert check({"type": "one_of", "values": ["yes", "no"]}, " Yes \n")[0] and not check({"type": "one_of", "values": ["yes", "no"]}, "yes.")[0]
    with pytest.raises(ValueError):
        check({"type": "contians", "text": "x"}, "x")


def test_current_prompt_passes_all_ten():
    assert len(CASES) == 10
    assert run_suite(CASES, recorded(CURRENT)) == {"total": 10, "passed": 10, "failures": []}


def test_changed_prompt_is_caught():
    report = run_suite(CASES, recorded(CHANGED))
    names = [n for n, _ in report["failures"]]
    assert report["total"] == 10 and report["passed"] == 7
    assert names == ["refund is billing", "Yoruba still JSON", "Yoruba still JSON", "reply promises no refund"]


def test_one_call_per_case():
    calls = []
    model = recorded(CURRENT)
    run_suite(CASES, lambda p: calls.append(p) or model(p))
    assert len(calls) == 10 and calls[0] == "Classify this message. Reply with JSON: category, urgency.\nMessage: I was charged twice"
