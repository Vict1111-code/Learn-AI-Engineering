from solution import split


def test_no_overlap_and_covers_all():
    tr, te = split(10, 0.3, seed=1)
    assert set(tr) & set(te) == set()
    assert sorted(tr + te) == list(range(10))


def test_sizes():
    tr, te = split(10, 0.3, seed=1)
    assert len(te) == 3 and len(tr) == 7


def test_reproducible():
    assert split(20, 0.25, seed=42) == split(20, 0.25, seed=42)


def test_seed_changes_split():
    assert split(50, 0.2, seed=1) != split(50, 0.2, seed=2)


def test_sorted():
    tr, te = split(10, 0.3, seed=5)
    assert tr == sorted(tr) and te == sorted(te)
