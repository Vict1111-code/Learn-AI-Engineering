import pytest
from solution import GateFailed, chain, refine, route, vote


def test_chain_passes_values_along():
    out = chain([str.strip, str.upper, lambda s: s + "!"], [None, lambda s: s.isupper(), None], "  hello ")
    assert out == "HELLO!"


def test_chain_stops_at_a_failed_gate():
    calls = []

    def step(x):
        calls.append(x)
        return x * 2
    with pytest.raises(GateFailed) as e:
        chain([step, step, step], [None, lambda v: v < 3, None], 1)
    assert e.value.index == 1 and e.value.output == 4 and calls == [1, 2]
    assert isinstance(e.value, Exception)


def test_route():
    handlers = {"billing": lambda m: "billing team", "tracking": lambda m: "tracking tool"}
    classify = lambda m: "billing" if "charged" in m else ("tracking" if "where" in m else "unknown")
    assert route("I was charged twice", classify, handlers, lambda m: "human") == ("billing", "billing team")
    assert route("where is it", classify, handlers, lambda m: "human") == ("tracking", "tracking tool")
    assert route("my cat is sad", classify, handlers, lambda m: "human") == ("unknown", "human")


def test_vote_runs_every_check():
    ran = []

    def check(result):
        def f(v):
            ran.append(result)
            return result
        return f
    assert vote([check(True), check(True), check(False)], "answer", quorum=2) is True
    assert ran == [True, True, False]
    assert vote([check(True), check(False), check(False)], "answer", quorum=2) is False
    assert vote([], "answer", quorum=0) is True


def test_refine_improves_until_the_judge_agrees():
    judge = lambda t: (len(t.split()) <= 5, "make it shorter")
    improve = lambda t, fb: " ".join(t.split()[:-2])
    text, rounds, ok = refine("one two three four five six seven eight nine", improve, judge, max_rounds=5)
    assert ok and rounds == 2 and text == "one two three four five"


def test_refine_stops_at_the_limit():
    seen = []
    judge = lambda t: (False, "never good enough")
    improve = lambda t, fb: seen.append(fb) or t + "."
    text, rounds, ok = refine("draft", improve, judge, max_rounds=3)
    assert (text, rounds, ok) == ("draft...", 3, False) and seen == ["never good enough"] * 3


def test_refine_no_rounds_when_already_good():
    assert refine("fine", lambda t, f: 1 / 0, lambda t: (True, ""), 3) == ("fine", 0, True)
