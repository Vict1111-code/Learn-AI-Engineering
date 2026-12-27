from solution import dedupe, find_leaks, jaccard, normalise, shingles


def test_normalise():
    assert normalise("  Is delivery FREE above 50,000 naira?? ") == "is delivery free above 50000 naira"
    assert normalise("Call 0800-123, ok") == "call 0800 123 ok"
    assert normalise("1,2345 and 12,345,678") == "1 2345 and 12345678"
    assert normalise("!!!") == ""


def test_shingles():
    assert shingles("a b c d") == {("a", "b", "c"), ("b", "c", "d")}
    assert shingles("hello there") == {("hello", "there")}
    assert shingles("...") == set()
    assert shingles("a b c d", k=2) == {("a", "b"), ("b", "c"), ("c", "d")}


def test_jaccard():
    assert jaccard("Is delivery free above 50,000 naira?", "is delivery free above 50000 naira") == 1.0
    assert jaccard("", "") == 0.0
    assert round(jaccard("a b c d", "a b c e"), 3) == round(1 / 3, 3)


SEEN = [{"id": "dev1", "text": "How long does a refund take to reach my card?"},
        {"id": "shot2", "text": "Can I return an opened kettle?"},
        {"id": "faq3", "text": "Is delivery free above 50000 naira?"}]
TEST = [{"id": "t1", "text": "how long does a refund take to reach my card??"},
        {"id": "t2", "text": "What is the warranty on furniture?"},
        {"id": "t3", "text": "Is delivery free above 50,000 naira?"},
        {"id": "t4", "text": "Can I return an opened kettle bought last week?"}]


def test_find_leaks():
    assert find_leaks(TEST, SEEN) == [("t1", "dev1", 1.0), ("t3", "faq3", 1.0)]
    loose = find_leaks(TEST, SEEN, threshold=0.5)
    assert ("t4", "shot2", round(jaccard(TEST[3]["text"], SEEN[1]["text"]), 3)) in loose
    assert find_leaks(TEST, []) == []


def test_dedupe_keeps_first():
    cases = [{"id": "a", "text": "Where is my order?"}, {"id": "b", "text": "where is my order??"},
             {"id": "c", "text": "Where is my refund?"}, {"id": "d", "text": "WHERE IS MY ORDER"}]
    kept, dropped = dedupe(cases)
    assert [c["id"] for c in kept] == ["a", "c"] and dropped == [("b", "a"), ("d", "a")]
