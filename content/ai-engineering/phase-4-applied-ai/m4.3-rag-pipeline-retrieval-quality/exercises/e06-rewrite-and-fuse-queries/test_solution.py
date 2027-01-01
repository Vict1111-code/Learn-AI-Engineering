from solution import expand_abbreviations, fuse, is_follow_up, multi_query_search, standalone_query

TABLE = {"npo": "nil by mouth", "bp": "blood pressure"}


def test_expand_abbreviations():
    assert expand_abbreviations("NPO rules?", TABLE) == "NPO (nil by mouth) rules?"
    assert expand_abbreviations("check bp, then Bp again", TABLE) == "check bp (blood pressure), then Bp (blood pressure) again"
    assert expand_abbreviations("NPOs and bpm", TABLE) == "NPOs and bpm"
    assert expand_abbreviations("", TABLE) == ""


def test_is_follow_up():
    assert is_follow_up("and for adults?") and is_follow_up("What about night shifts")
    assert is_follow_up("How long does it last?") and is_follow_up("Can they eat before?")
    assert not is_follow_up("NPO rules for children") and not is_follow_up("Is there a fasting rule")
    assert not is_follow_up("android tablets")


class Rewriter:
    def __init__(self, reply):
        self.reply, self.prompts = reply, []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        return self.reply


def test_standalone_query_rewrites_follow_ups_once():
    r = Rewriter("  How long must adults fast before surgery?  ")
    out = standalone_query(["How long must children fast before surgery?"], "and for adults?", r)
    assert out == "How long must adults fast before surgery?"
    assert len(r.prompts) == 1
    assert "children fast" in r.prompts[0] and "and for adults?" in r.prompts[0]


def test_standalone_query_skips_and_falls_back():
    r = Rewriter("anything")
    assert standalone_query(["q"], "NPO rules for children", r) == "NPO rules for children"
    assert standalone_query([], "and for adults?", r) == "and for adults?"
    assert r.prompts == []
    assert standalone_query(["q"], "and for adults?", Rewriter("   ")) == "and for adults?"
    assert standalone_query(["q"], "and for adults?", Rewriter("x" * 201)) == "and for adults?"


def test_fuse():
    assert fuse([["a", "b", "c"], ["b", "a", "d"]], 3) == ["a", "b", "c"]
    assert fuse([["x", "y"], ["y", "z"], ["y"]], 2) == ["y", "x"]
    assert fuse([["a", "a", "b"]], 2, c=0) == ["a", "b"]          # a second "a" does not count
    assert fuse([], 5) == []


def test_multi_query_search():
    index = {
        "npo rules for children": ["p4", "p2", "p9"],
        "nil by mouth rules for children": ["p2", "p4", "p7"],
        "fasting before surgery children": ["p2", "p7", "p1"],
    }
    calls = []

    def search(q, n):
        calls.append((q, n))
        return index[q.strip().lower()][:n]

    ids, n = multi_query_search(["NPO rules for children", "npo rules for children ", "Nil by mouth rules for children",
                                 "fasting before surgery children"], search, 3, per_query=3)
    assert n == 3 and [c[1] for c in calls] == [3, 3, 3]
    assert ids == ["p2", "p4", "p7"]
