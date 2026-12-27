import math

import pytest
from solution import BM25, hybrid_search, rrf, tokenize

DOCS = {
    "augmentin": "Augmentin 625 tablets, amoxicillin and clavulanic acid, antibiotic",
    "amoxil": "Amoxil capsules, amoxicillin antibiotic for infections",
    "cold": "Tablets for a running nose and sneezing, antihistamine",
    "orders": "Track order ORD-554433 or any order with your order number",
    "long": "antibiotic " * 30 + "information leaflet",
}


def test_tokenize():
    assert tokenize("ORD-554433, Augmentin 625!") == ["ord", "554433", "augmentin", "625"]


def test_idf_rare_words_count_more():
    bm = BM25(DOCS)
    assert bm.idf("625") > bm.idf("antibiotic") > 0
    assert bm.idf("625") == pytest.approx(math.log(1 + (5 - 1 + 0.5) / 1.5))
    assert bm.idf("never-seen") == pytest.approx(math.log(1 + 5.5 / 0.5))


def test_score_formula():
    bm = BM25({"a": "x y y", "b": "x"}, k1=1.2, b=0.75)
    avg = 2.0
    tf, length = 2, 3
    want = bm.idf("y") * tf * 2.2 / (tf + 1.2 * (1 - 0.75 + 0.75 * length / avg))
    assert bm.score("y", "a") == pytest.approx(want)
    assert bm.score("y y y", "a") == pytest.approx(want)        # each query term counts once
    assert bm.score("z", "a") == 0.0


def test_exact_names_and_codes_win():
    bm = BM25(DOCS)
    assert bm.search("Augmentin 625", 1) == ["augmentin"]
    assert bm.search("ORD-554433", 1) == ["orders"]


def test_long_documents_do_not_win_by_repetition():
    bm = BM25(DOCS)
    assert bm.search("amoxicillin antibiotic", 2)[0] in {"augmentin", "amoxil"}


def test_search_with_allowed():
    bm = BM25(DOCS)
    assert bm.search("antibiotic", 5, allowed={"cold", "amoxil"}) == ["amoxil"]
    assert bm.search("nothing matches this", 5) == []


def test_rrf():
    assert rrf([["a", "b", "c"], ["c", "a", "d"]]) == ["a", "c", "b", "d"]
    assert rrf([["x"], ["y"]]) == ["x", "y"]
    assert rrf([["b", "a"]], k=1) == ["b", "a"]


def unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]


VECS = {"augmentin": unit([1, 0.2, 0]), "amoxil": unit([1, 0.3, 0]), "cold": unit([0, 1, 0]),
        "orders": unit([0, 0, 1]), "long": unit([0.9, 0.1, 0.1])}
META = {"augmentin": {"lang": "en", "stock": "lagos"}, "amoxil": {"lang": "en", "stock": "kano"},
        "cold": {"lang": "en", "stock": "lagos"}, "orders": {"lang": "en", "stock": "all"}, "long": {"lang": "fr", "stock": "lagos"}}


def test_hybrid_gets_both_kinds_of_query():
    bm = BM25(DOCS)
    assert hybrid_search("Augmentin 625", unit([1, 0.25, 0]), bm, VECS, 1) == ["augmentin"]
    assert hybrid_search("my nose keeps running", unit([0.05, 1, 0]), bm, VECS, 1) == ["cold"]


def test_filter_comes_first():
    bm = BM25(DOCS)
    res = hybrid_search("antibiotic", unit([1, 0.2, 0]), bm, VECS, 5, where={"stock": "kano"}, metadata=META)
    assert res == ["amoxil"]
    assert hybrid_search("antibiotic", unit([1, 0.2, 0]), bm, VECS, 5, where={"lang": "fr"}, metadata=META) == ["long"]


def test_rare_filter_value_still_returns_results():
    docs = {f"p{i:03d}": f"paracetamol tablets pack {i}" for i in range(300)}
    docs["p999"] = "paracetamol syrup for children"
    vecs = {d: unit([1, (i % 7) / 10, 0]) for i, d in enumerate(docs)}
    meta = {d: {"stock": "kano"} for d in docs}
    meta["p999"] = {"stock": "yola"}
    meta["p017"] = {"stock": "yola"}
    res = hybrid_search("paracetamol", unit([1, 0, 0]), BM25(docs), vecs, 5, where={"stock": "yola"}, metadata=meta, depth=20)
    assert sorted(res) == ["p017", "p999"]
