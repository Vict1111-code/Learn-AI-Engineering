import pytest
from solution import content_words, context_recall, faithfulness, report, support

TEXTS = {"r1": "Bank refunds can take up to 10 working days.",
         "c1": "Card refunds usually arrive within 5 working days.",
         "d1": "Riders deliver between 9am and 6pm."}
GOLDEN = [
    {"qid": "q1", "question": "How long do bank refunds take?", "relevant": ["r1"], "answerable": True},
    {"qid": "q2", "question": "Card refund time?", "relevant": ["c1", "r1"], "answerable": True},
    {"qid": "q3", "question": "Do you deliver on Sundays?", "relevant": [], "answerable": False},
    {"qid": "q4", "question": "Is there a refund fee?", "relevant": [], "answerable": False},
    {"qid": "q5", "question": "When do riders come?", "relevant": ["d1"], "answerable": True},
]
RESULTS = [
    {"qid": "q1", "sent": ["r1", "d1"], "answer": "...", "refused": False,
     "citations": [("Bank refunds can take up to 10 working days.", ["r1"])]},
    {"qid": "q2", "sent": ["c1"], "answer": "...", "refused": False,
     "citations": [("Card refunds arrive within 5 working days.", ["c1"]), ("Refunds are free for premium members.", ["c1"])]},
    {"qid": "q3", "sent": [], "answer": "I could not find this.", "refused": True, "citations": []},
    {"qid": "q4", "sent": ["r1"], "answer": "...", "refused": False, "citations": [("No fee is charged.", [])]},
]


def test_content_words():
    assert content_words("Bank refunds CAN take up to 10 days!") == {"bank", "refunds", "take", "10", "days"}


def test_support():
    assert support("Bank refunds take 10 weeks", [TEXTS["r1"]]) == pytest.approx(4 / 5)
    assert support("Refunds are free for premium members.", [TEXTS["c1"]]) == pytest.approx(1 / 4)
    assert support("Bank refunds within 5 days", [TEXTS["r1"], TEXTS["c1"]]) == 1.0
    assert support("the and of", [TEXTS["r1"]]) == 1.0
    assert support("anything here", []) == 0.0


def test_faithfulness():
    assert faithfulness(RESULTS[0], TEXTS) == 1.0
    assert faithfulness(RESULTS[1], TEXTS) == 0.5
    assert faithfulness(RESULTS[2], TEXTS) is None
    assert faithfulness(RESULTS[3], TEXTS) == 0.0          # a sentence that cites nothing is unsupported
    assert faithfulness(RESULTS[1], TEXTS, threshold=0.2) == 1.0


def test_context_recall():
    assert context_recall(GOLDEN[0], RESULTS[0]) == 1.0
    assert context_recall(GOLDEN[1], RESULTS[1]) == 0.5
    assert context_recall(GOLDEN[2], RESULTS[2]) is None


def test_report():
    rep = report(GOLDEN, RESULTS, TEXTS)
    assert rep["context_recall"] == pytest.approx((1.0 + 0.5 + 0.0) / 3)     # q5 has no result: nothing sent
    assert rep["faithfulness"] == pytest.approx((1.0 + 0.5 + 0.0) / 3)
    assert rep["refusal_rate_unanswerable"] == 0.5
    assert rep["false_refusal_rate"] == pytest.approx(1 / 3)                  # q5 counts as refused
    assert rep["missing_context"] == ["q5"]
    assert rep["unfaithful"] == ["q2", "q4"]
