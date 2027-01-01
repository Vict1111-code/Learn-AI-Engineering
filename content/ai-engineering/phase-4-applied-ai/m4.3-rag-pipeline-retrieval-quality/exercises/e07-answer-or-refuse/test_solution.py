from solution import REFUSAL, answer, split_answer

P = {
    "r12": {"id": "r12", "text": "Members may retire from age 60."},
    "r14": {"id": "r14", "text": "Early retirement is allowed from age 55 with a reduced pension."},
    "r30": {"id": "r30", "text": "Lump sums are paid within 30 days of approval."},
    "r02": {"id": "r02", "text": "The office opens at 8 a.m."},
}


def retriever(hits):
    return lambda q: [(P[i], s) for i, s in hits]


class Model:
    def __init__(self, reply):
        self.reply, self.seen = reply, []

    def __call__(self, messages):
        self.seen.append(messages)
        return self.reply


def test_split_answer():
    assert split_answer("You can retire at 60 [1]. Early is 55 [2][3]! Thanks.") == [
        ("You can retire at 60 [1].", [1]), ("Early is 55 [2][3]!", [2, 3]), ("Thanks.", [])]
    assert split_answer("") == []


def test_a_grounded_answer():
    m = Model("You may retire from age 60 [1]. Early retirement starts at 55 with a smaller pension [2].")
    out = answer("When can I retire?", retriever([("r12", 0.9), ("r14", 0.8), ("r02", 0.2)]), m)
    assert out == {"answer": "You may retire from age 60 [1]. Early retirement starts at 55 with a smaller pension [2].",
                   "sources": ["r12", "r14"], "refused": False, "dropped": 0, "model_calls": 1}
    system, user = m.seen[0]
    assert REFUSAL in system["content"] and "[1]" in system["content"]
    assert user["content"] == ("[1] Members may retire from age 60.\n"
                               "[2] Early retirement is allowed from age 55 with a reduced pension.\n\n"
                               "Question: When can I retire?")


def test_refuse_without_calling_the_model():
    m = Model("should not be used")
    out = answer("Can I borrow against my pension?", retriever([("r02", 0.3)]), m)
    assert out == {"answer": REFUSAL, "sources": [], "refused": True, "dropped": 0, "model_calls": 0}
    assert m.seen == []


def test_the_model_refuses():
    out = answer("q", retriever([("r12", 0.9)]), Model("  " + REFUSAL + "\n"))
    assert out["refused"] and out["model_calls"] == 1 and out["sources"] == []


def test_invented_and_missing_citations_are_dropped():
    m = Model("Lump sums come within 30 days [1]. You also get a bonus [4]. Call us anytime. Retire at 60 [2][1].")
    out = answer("q", retriever([("r30", 0.7), ("r12", 0.6)]), m)
    assert out["answer"] == "Lump sums come within 30 days [1]. Retire at 60 [2][1]."
    assert out["sources"] == ["r30", "r12"] and out["dropped"] == 2


def test_nothing_left_becomes_a_refusal():
    out = answer("q", retriever([("r12", 0.9)]), Model("Retire whenever you like [3]."))
    assert out == {"answer": REFUSAL, "sources": [], "refused": True, "dropped": 1, "model_calls": 1}


def test_limits_on_passages():
    m = Model("A [3].")
    out = answer("q", retriever([("r12", 0.9), ("r14", 0.9), ("r30", 0.9), ("r02", 0.9)]), m, max_passages=2)
    assert out["refused"] and "[3]" not in m.seen[0][1]["content"]
    out = answer("q", retriever([("r12", 0.5)]), Model("Yes [1]."), min_score=0.5)
    assert out["sources"] == ["r12"]
