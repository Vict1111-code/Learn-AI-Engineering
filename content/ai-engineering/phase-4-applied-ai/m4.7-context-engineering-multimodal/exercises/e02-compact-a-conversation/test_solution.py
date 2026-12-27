import pytest
from solution import compact

H = [
    {"role": "user", "text": "My order A-1001 has not arrived. I paid 18500 naira.", "pinned": True},
    {"role": "assistant", "text": "Let me check the order."},
    {"role": "tool", "text": "A-1001 shipped 10 Dec, courier GIG, ETA 14 Dec, weight 2kg, depot Ikeja"},
    {"role": "assistant", "text": "It shipped on 10 Dec and should arrive by 14 Dec."},
    {"role": "user", "text": "Today is the 16th and nothing came."},
    {"role": "assistant", "text": "Sorry about that. I will open a trace."},
    {"role": "tool", "text": "trace TR-55 opened, answer within 48 hours"},
    {"role": "assistant", "text": "Trace TR-55 is open. You will hear within 48 hours."},
    {"role": "user", "text": "Can I get a refund if it is lost?"},
]


def words(turn):
    return len(turn["text"].split())


def recorder():
    calls = []

    def summarise(turns):
        calls.append([t["text"] for t in turns])
        return f"summary of {len(turns)} turns"
    summarise.calls = calls
    return summarise


def test_fits_already():
    s = recorder()
    r = compact(H, budget=500, keep_last=3, summarise=s, count=words)
    assert r == {"history": H, "summarised": 0} and s.calls == []


def test_window_moves_back_to_keep_the_call():
    s = recorder()
    r = compact(H, budget=60, keep_last=3, summarise=s, count=words)
    roles = [t["role"] for t in r["history"]]
    assert roles == ["summary", "user", "assistant", "tool", "assistant", "user"]
    assert r["history"][1] is H[0] or r["history"][1] == H[0]
    assert r["history"][2]["text"] == "Sorry about that. I will open a trace."
    assert r["summarised"] == 4 and len(s.calls) == 1
    assert s.calls[0][0] == "Let me check the order." and len(s.calls[0]) == 4


def test_pinned_is_never_summarised():
    s = recorder()
    r = compact(H, budget=60, keep_last=3, summarise=s, count=words)
    assert all("A-1001 has not arrived" not in t for t in s.calls[0])
    assert any(t.get("pinned") for t in r["history"])


def test_window_shrinks_until_it_fits():
    s = recorder()
    r = compact(H, budget=25, keep_last=4, summarise=s, count=words)
    total = sum(words(t) for t in r["history"])
    assert total <= 25
    assert r["history"][-1]["text"] == "Can I get a refund if it is lost?"
    assert r["history"][0]["role"] == "summary" and r["history"][1].get("pinned")
    assert r["history"][2]["role"] != "tool"
    assert r["summarised"] == len(s.calls[-1])


def test_impossible_budget():
    with pytest.raises(ValueError):
        compact(H, budget=5, keep_last=3, summarise=recorder(), count=words)


def test_pinned_turn_inside_the_window_appears_once():
    h = [{"role": "user", "text": "one two three four"}, {"role": "assistant", "text": "five six seven"},
         {"role": "user", "text": "order A-7", "pinned": True}, {"role": "assistant", "text": "noted"}]
    s = recorder()
    r = compact(h, budget=9, keep_last=2, summarise=s, count=words)
    assert [t["text"] for t in r["history"]] == ["summary of 2 turns", "order A-7", "noted"]
    assert r["summarised"] == 2
