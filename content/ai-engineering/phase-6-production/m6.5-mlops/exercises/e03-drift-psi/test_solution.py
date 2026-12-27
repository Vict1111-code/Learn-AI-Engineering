import random

from solution import bin_edges, ks, oov_rate, psi, shares

rng = random.Random(5)
REF = [rng.gauss(50, 10) for _ in range(2000)]
SAME = [rng.gauss(50, 10) for _ in range(2000)]
SHIFTED = [rng.gauss(58, 10) for _ in range(2000)]


def test_bins_and_shares():
    assert bin_edges(list(range(10)), 5) == [2, 4, 6, 8]
    assert shares([0, 1, 2, 3, 8, 9], [2, 4, 6, 8]) == [2 / 6, 2 / 6, 0.0001, 0.0001, 2 / 6]


def test_psi():
    assert psi(REF, REF) == 0.0
    assert psi(REF, SAME) < 0.02
    assert 0.25 < psi(REF, SHIFTED) < 1.0


def test_ks():
    assert ks([1, 2, 3], [1, 2, 3]) == 0.0
    assert ks([1, 2, 3, 4], [3, 4, 5, 6]) == 0.5
    assert ks(REF, SAME) < 0.05 < 0.25 < ks(REF, SHIFTED)


def test_oov():
    vocab = {"card", "charged", "twice", "parcel", "late"}
    assert oov_rate(vocab, ["Card charged twice", "parcel late"]) == 0.0
    assert oov_rate(vocab, ["app wont pair", "card charged"]) == 0.6
    assert oov_rate(vocab, []) == 0.0
