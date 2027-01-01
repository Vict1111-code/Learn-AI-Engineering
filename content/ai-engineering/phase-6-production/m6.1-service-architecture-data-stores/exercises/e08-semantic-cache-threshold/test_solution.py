import numpy as np

from solution import SemanticCache, cosine, evaluate, safest_threshold


def test_cosine():
    assert cosine([1, 0], [1, 0]) == 1.0
    assert cosine([1, 0], [0, 2]) == 0.0
    assert round(cosine([1, 1], [1, 0]), 4) == 0.7071
    assert cosine([0, 0], [1, 2]) == 0.0
    assert isinstance(cosine(np.array([1.0, 2.0]), [2, 4]), float)


def test_lookup_uses_the_closest_entry_above_the_threshold():
    c = SemanticCache(threshold=0.9)
    c.add("kora", [1.0, 0.0, 0.0], "Refunds take 7 to 10 working days.")
    c.add("kora", [0.9, 0.3, 0.0], "Delivery to Lekki is free over 50,000 naira.")
    assert c.lookup("kora", [1.0, 0.05, 0.0]) == "Refunds take 7 to 10 working days."
    assert c.lookup("kora", [0.85, 0.35, 0.0]) == "Delivery to Lekki is free over 50,000 naira."
    assert c.lookup("kora", [0.0, 0.0, 1.0]) is None


def test_never_another_tenants_answer():
    c = SemanticCache(threshold=0.5)
    c.add("lumen", [1.0, 0.0], "Bulbs have a two-year guarantee.")
    assert c.lookup("kora", [1.0, 0.0]) is None
    c.add("kora", [0.6, 0.8], "Kettles have a one-year guarantee.")
    assert c.lookup("kora", [1.0, 0.0]) == "Kettles have a one-year guarantee."


def test_threshold_is_inclusive():
    c = SemanticCache(threshold=0.6)
    c.add("kora", [0.6, 0.8], "yes")
    assert c.lookup("kora", [1.0, 0.0]) == "yes"
    c.threshold = 0.61
    assert c.lookup("kora", [1.0, 0.0]) is None


PAIRS = [(0.99, True), (0.97, True), (0.95, True), (0.94, False), (0.93, True),
         (0.91, False), (0.90, True), (0.86, False), (0.80, False), (0.70, True)]


def test_evaluate_counts_hits_and_wrong_reuses():
    assert evaluate(PAIRS, 0.95) == {"hits": 3, "wrong_hits": 0, "hit_rate": 0.3, "wrong_hit_rate": 0.0}
    assert evaluate(PAIRS, 0.9) == {"hits": 7, "wrong_hits": 2, "hit_rate": 0.7, "wrong_hit_rate": 0.286}
    assert evaluate(PAIRS, 1.0) == {"hits": 0, "wrong_hits": 0, "hit_rate": 0.0, "wrong_hit_rate": 0.0}
    assert evaluate([], 0.9)["hit_rate"] == 0.0


def test_safest_threshold():
    assert safest_threshold(PAIRS, [0.8, 0.9, 0.95, 0.98]) == 0.95
    assert safest_threshold(PAIRS, [0.8, 0.9, 0.95], max_wrong=0.25) == 0.95
    assert safest_threshold(PAIRS, [0.9, 0.93], max_wrong=0.3) == 0.9
    assert safest_threshold(PAIRS, [0.5, 1.0]) is None
