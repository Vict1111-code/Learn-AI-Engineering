import random

import pytest
from solution import IVFIndex, exact_search, kmeans, recall_vs_exact


def clumps(seed=3, n_clumps=8, per=40, dims=6, spread=1.0):
    rng = random.Random(seed)
    centres = [[rng.gauss(0, 1) for _ in range(dims)] for _ in range(n_clumps)]
    vectors = [[c + rng.gauss(0, spread * 0.6) for c in centre] for centre in centres for _ in range(per)]
    ids = [f"a{i:03d}" for i in range(len(vectors))]
    queries = [[x + rng.gauss(0, 0.4) for x in vectors[rng.randrange(len(vectors))]] for _ in range(30)]
    return ids, vectors, queries


def test_kmeans_separates_obvious_groups():
    vs = [[0.0, 0.0], [0.1, 0.0], [0.0, 0.1], [10.0, 10.0], [10.1, 10.0], [10.0, 10.1]]
    cs = sorted(kmeans(vs, 2, 5, seed=1))
    assert cs[0] == pytest.approx([1 / 30, 1 / 30]) and cs[1] == pytest.approx([10 + 1 / 30, 10 + 1 / 30])


def test_kmeans_start_is_seeded():
    vs = [[float(i), 0.0] for i in range(10)]
    start = random.Random(4).sample(range(10), 3)
    assert kmeans(vs, 3, 0, seed=4) == [vs[i] for i in start]
    assert kmeans(vs, 3, 5, seed=4) == kmeans(vs, 3, 5, seed=4)


def test_empty_centre_stays():
    vs = [[0.0], [0.0], [0.0]]
    assert kmeans(vs, 2, 3, seed=0) == [[0.0], [0.0]]


def test_exact_search_ties_by_id():
    assert exact_search(["b", "a", "c"], [[1.0], [1.0], [5.0]], [0.0], 2) == ["a", "b"]


def test_all_lists_is_exact():
    ids, vs, qs = clumps()
    idx = IVFIndex(8, seed=2)
    idx.build(ids, vs)
    for q in qs[:10]:
        assert idx.search(q, 5, nprobe=8) == exact_search(ids, vs, q, 5)
        assert idx.last_scanned == len(vs)
    assert recall_vs_exact(idx, ids, vs, qs, 5, 8) == 1.0


def test_fewer_lists_scan_less_and_recall_grows():
    ids, vs, qs = clumps(spread=1.6)
    idx = IVFIndex(8, seed=2)
    idx.build(ids, vs)
    idx.search(qs[0], 5, nprobe=1)
    assert 0 < idx.last_scanned < len(vs)
    r = [recall_vs_exact(idx, ids, vs, qs, 5, p) for p in (1, 2, 4, 8)]
    assert r == sorted(r) and r[0] < 1.0 and r[-1] == 1.0


def test_every_vector_is_in_one_list():
    ids, vs, _ = clumps()
    idx = IVFIndex(5, seed=1)
    idx.build(ids, vs)
    assert sorted(i for lst in idx.lists for i, _ in lst) == sorted(ids)
