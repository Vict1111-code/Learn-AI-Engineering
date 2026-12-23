import random

import pytest
from solution import exact_duplicates, jaccard, looks_like_prose, minhash, near_duplicates, normalize, shingles, similarity

# Invented for this exercise.
STORY = ("The state government has approved a new market in Otukpo for farmers who sell yams, maize and rice. "
         "Traders welcomed the decision on Monday and said the old market was too small for the growing town. "
         "Work on the roads around the market will begin in March, according to the commissioner.")


def test_normalize():
    assert normalize("  Hello,   WORLD!\n") == "hello world"
    assert normalize("Ọjà-ńlá, 2024") == "ọjà ńlá 2024"
    assert normalize("...") == ""


def test_exact_duplicates():
    docs = ["A b c.", "x", "a  B c", "y", "x!", "A b c"]
    assert exact_duplicates(docs) == [0, 1, 3]
    assert exact_duplicates([]) == []


def test_shingles():
    assert shingles("one two three four five six", n=5) == {"one two three four five", "two three four five six"}
    assert shingles("Only three words!") == {"only three words"}
    assert shingles(" ... ") == set()
    assert len(shingles(STORY, n=3)) == len(normalize(STORY).split()) - 2


def test_jaccard():
    assert jaccard({1, 2, 3}, {2, 3, 4}) == 0.5 and jaccard(set(), set()) == 1.0 and jaccard({1}, set()) == 0.0


def test_minhash():
    s = shingles(STORY)
    a, b = minhash(s), minhash(set(s))
    assert len(a) == 64 and a == b and all(isinstance(v, int) and 0 <= v < 2 ** 64 for v in a)
    assert minhash(set(), k=3) == [2 ** 64] * 3
    assert minhash(s, k=8) == a[:8]


def test_minhash_estimates_jaccard():
    rng = random.Random(0)
    words = [f"w{i}" for i in range(400)]
    a = {" ".join(rng.sample(words, 3)) for _ in range(300)}
    b = set(sorted(a)[:200]) | {" ".join(rng.sample(words, 3)) for _ in range(100)}
    true = jaccard(a, b)
    assert abs(similarity(minhash(a, 256), minhash(b, 256)) - true) < 0.08


def test_near_duplicates():
    changed_date = STORY.replace("Monday", "Tuesday")
    reworded = STORY.replace("approved", "agreed to build").replace("Traders", "Market women")
    other = ("Heavy rain in Makurdi has flooded several streets near the river, and the emergency agency asked people "
             "living close to the bank to move to higher ground until the water goes down later this week.")
    keep = near_duplicates([STORY, other, changed_date, reworded, other + " Thank you."])
    assert keep[:2] == [0, 1] and 2 not in keep and 4 not in keep


def test_near_duplicates_keeps_different_texts():
    rng = random.Random(1)
    words = "farmer market river school road rain yam maize price town state money water bridge".split()
    docs = [" ".join(rng.choice(words) for _ in range(60)) for _ in range(6)]
    assert near_duplicates(docs) == list(range(6))


def test_looks_like_prose():
    assert looks_like_prose(STORY)
    assert not looks_like_prose("Home | News | Sports | Login")
    assert not looks_like_prose(" ".join(["12:45 | 08/03 ##"] * 20))
    assert not looks_like_prose(" ".join(["a"] * 40))
