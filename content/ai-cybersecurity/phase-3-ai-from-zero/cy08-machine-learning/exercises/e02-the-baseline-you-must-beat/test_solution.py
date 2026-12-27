from solution import baseline


def test_majority():
    assert baseline([0, 0, 0, 1]) == {"label": 0, "accuracy": 0.75}


def test_majority_not_first():
    # first element is 1, but 0 is the majority
    assert baseline([1, 0, 0, 0])["label"] == 0


def test_rare_positive():
    y = [0] * 95 + [1] * 5
    r = baseline(y)
    assert r["label"] == 0 and r["accuracy"] == 0.95


def test_tie_goes_to_smaller_label():
    assert baseline([1, 1, 2, 2])["label"] == 1


def test_empty():
    assert baseline([]) == {"label": None, "accuracy": 0.0}
