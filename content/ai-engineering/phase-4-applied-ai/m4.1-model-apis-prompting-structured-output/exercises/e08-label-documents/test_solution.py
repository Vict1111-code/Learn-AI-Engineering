import pytest
from solution import label_document, label_report, parse_label

CATS = ["Invoice", "Court notice", "Contract", "Letter"]


def test_a_good_label_is_cleaned():
    reply = 'Here you go: {"category": "court NOTICE", "tags": [" Hearing Date", "lagos", "hearing date", ""], "language": "en", "confidence": 0.9}'
    assert parse_label(reply, CATS) == {"category": "Court notice", "tags": ["hearing-date", "lagos"],
                                        "language": "en", "confidence": 0.9}


def test_every_problem_is_listed():
    reply = '{"category": "gossip", "tags": ["a", "b", "c", "d", "e", "f"], "language": "English", "confidence": "high"}'
    with pytest.raises(ValueError) as e:
        parse_label(reply, CATS)
    lines = str(e.value).splitlines()
    assert [l.split(":")[0] for l in lines] == ["category", "tags", "language", "confidence"]
    assert "gossip" in lines[0]


def test_json_problems_and_missing_fields():
    for bad in ["no json here", "{not json}", "[1, 2]"]:
        with pytest.raises(ValueError) as e:
            parse_label(bad, CATS)
        assert str(e.value).startswith("json:")
    with pytest.raises(ValueError) as e:
        parse_label('{"category": "Invoice", "tags": [], "language": "fr", "confidence": true}', CATS)
    assert str(e.value).startswith("confidence:")
    with pytest.raises(ValueError) as e:
        parse_label('{"category": "Invoice", "language": "fr", "confidence": 1}', CATS)
    assert str(e.value).startswith("tags:")


class Recorded:
    def __init__(self, replies):
        self.replies = list(replies)
        self.seen = []

    def __call__(self, messages):
        self.seen.append(messages)
        return self.replies.pop(0)


GOOD = '{"category": "Invoice", "tags": ["unpaid"], "language": "fr", "confidence": 0.8}'


def test_label_on_the_first_try():
    m = Recorded([GOOD])
    out = label_document("Facture n° 118, montant dû...", m, CATS)
    assert out == {"category": "Invoice", "tags": ["unpaid"], "language": "fr", "confidence": 0.8, "calls": 1}
    system, user = m.seen[0]
    assert system["role"] == "system" and all(c in system["content"] for c in CATS)
    assert user == {"role": "user", "content": "Facture n° 118, montant dû..."}


def test_one_repair_then_success():
    m = Recorded(['{"category": "Bill", "tags": [], "language": "fr", "confidence": 0.8}', GOOD])
    out = label_document("Facture", m, CATS)
    assert out["category"] == "Invoice" and out["calls"] == 2
    second = m.seen[1]
    assert len(second) == 4 and second[2]["role"] == "assistant"
    assert second[3]["content"].startswith("Your last reply was not valid.") and "category:" in second[3]["content"]


def test_needs_review_after_the_repairs_run_out():
    m = Recorded(["sorry", "still sorry", "no"])
    assert label_document("???", m, CATS, max_repairs=2) == {
        "category": "needs review", "tags": [], "language": None, "confidence": 0.0, "calls": 3}
    assert label_document("???", Recorded(["x"]), CATS, max_repairs=0)["calls"] == 1


def test_report():
    labels = [
        {"category": "Invoice", "tags": ["unpaid", "lagos"], "language": "en", "confidence": 0.9},
        {"category": "Invoice", "tags": ["unpaid"], "language": "fr", "confidence": 0.7},
        {"category": "Court notice", "tags": ["hearing-date", "lagos"], "language": "en", "confidence": 0.95},
        {"category": "needs review", "tags": [], "language": None, "confidence": 0.0},
        {"category": "Letter", "tags": ["abuja"], "language": "en", "confidence": 0.6},
    ]
    assert label_report(labels) == {
        "by_category": {"Invoice": 2, "Court notice": 1, "needs review": 1, "Letter": 1},
        "by_language": {"en": 3, "fr": 1},
        "needs_review": 1,
        "top_tags": [("lagos", 2), ("unpaid", 2), ("abuja", 1)],
    }
