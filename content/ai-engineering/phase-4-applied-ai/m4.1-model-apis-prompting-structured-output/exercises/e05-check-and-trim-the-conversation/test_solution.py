import pytest
from solution import check_conversation, estimate_tokens, message_cost, trim_history

SYSTEM = {"role": "system", "content": "You help customers of Kudi Savings. Be brief."}


def chat(*pairs):
    out = [SYSTEM]
    for q, a in pairs:
        out.append({"role": "user", "content": q})
        if a is not None:
            out.append({"role": "assistant", "content": a})
    return out


def test_estimates():
    assert estimate_tokens("") == 1
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("abcde") == 2
    assert message_cost({"role": "user", "content": "x" * 40}) == 14


def test_a_good_conversation_has_no_problems():
    conv = chat(("Hi", "Hello! How can I help?"), ("What is my balance?", None))
    assert check_conversation(conv) == []
    assert check_conversation([{"role": "user", "content": "Hi"}]) == []


def test_each_problem_is_named():
    conv = [
        {"role": "system", "content": "Rules."},
        {"role": "assistant", "content": "Welcome!"},
        {"role": "bot", "content": "Hello"},
        {"role": "user", "content": "  "},
        {"role": "user", "content": "Are you there?"},
        {"role": "system", "content": "New rules."},
        {"role": "assistant", "content": "Yes."},
    ]
    assert check_conversation(conv) == [
        (1, "starts with assistant"),
        (2, "bad role"),
        (3, "empty content"),
        (4, "same role twice"),
        (5, "system not first"),
        (6, "last not user"),
    ]


def test_edge_cases():
    assert check_conversation([]) == [(0, "last not user")]
    assert check_conversation([SYSTEM]) == [(0, "last not user")]
    assert check_conversation([{"role": "user", "content": None}]) == [(0, "empty content")]


def test_trim_keeps_everything_when_it_fits():
    conv = chat(("Hi", "Hello!"), ("Balance?", None))
    out = trim_history(conv, 1000)
    assert out == conv and out is not conv


def test_trim_drops_whole_old_turns():
    conv = chat(("a" * 40, "b" * 40), ("c" * 40, "d" * 40), ("e" * 40, None))
    fixed = message_cost(SYSTEM)                         # 4 + 12 = 16
    assert fixed == 16
    out = trim_history(conv, fixed + 14 * 3)             # room for three messages of 14
    assert out == [SYSTEM] + conv[3:]
    assert out[1]["role"] == "user"
    out = trim_history(conv, fixed + 14 * 4)             # room for four, but a tail of four starts with an assistant
    assert out == [SYSTEM] + conv[3:]
    assert len(conv) == 6                                 # the input is unchanged


def test_trim_without_system_and_when_nothing_fits():
    conv = chat(("a" * 40, "b" * 40), ("c" * 40, None))[1:]
    assert trim_history(conv, 14) == conv[-1:]
    with pytest.raises(ValueError):
        trim_history(chat(("a" * 400, None)), 50)
