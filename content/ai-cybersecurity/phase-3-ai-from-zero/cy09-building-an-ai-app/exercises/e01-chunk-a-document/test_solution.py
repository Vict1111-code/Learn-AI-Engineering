from solution import chunk


def test_overlap():
    assert chunk("a b c d e", size=3, overlap=1) == ["a b c", "c d e", "e"]


def test_no_overlap():
    assert chunk("a b c d", size=2, overlap=0) == ["a b", "c d"]


def test_shares_words():
    out = chunk("one two three four five", size=3, overlap=2)
    # step is 1, so each chunk shares two words with the next
    assert out[0] == "one two three" and out[1] == "two three four"


def test_empty():
    assert chunk("", size=3, overlap=1) == []


def test_chunk_size():
    out = chunk("w " * 10, size=4, overlap=1)
    assert all(len(c.split()) <= 4 for c in out)
