from solution import severity


def test_high():
    assert severity(3, 2) == "high"      # 6
    assert severity(3, 3) == "high"      # 9


def test_medium():
    assert severity(1, 3) == "medium"    # 3
    assert severity(2, 2) == "medium"    # 4


def test_low():
    assert severity(1, 2) == "low"       # 2
    assert severity(1, 1) == "low"       # 1


def test_likelihood_matters():
    # impact alone would call this high; low likelihood makes it medium
    assert severity(3, 1) == "medium"    # 3
