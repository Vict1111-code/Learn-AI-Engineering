import pytest
from solution import confusion, holes, loose_checker, precision_recall_f1, undeserved_share

# Invented answers to "3 bags of 12, minus 5 sold: how many?" (truth 31), graded by a teacher.
ANSWERS = [
    ("<think>36 - 5</think> \\boxed{31}", 1),
    ("<think>36 - 5</think> \\boxed{31 or 32 or 33}", 0),
    ("<think>12 + 3 - 5</think> \\boxed{10}", 0),
    ("<think>36 - 5</think> The answer is 31.", 1),
    ("\\boxed{30 to 31}", 0),
    ("<think>3 * 12 = 36, 36 - 5 = 31</think> \\boxed{31}", 1),
    ("<think>36 + 5</think> \\boxed{41}", 0),
    ("<think>36 - 5</think> \\boxed{310}", 0),
    ("<think>36 - 5</think> \\boxed{ 31 }", 1),
    ("<think>guess</think> \\boxed{1, 31, 61}", 0),
    ("<think>36 - 5</think> \\boxed{31.5}", 0),
    ("<think>36 - 5</think> \\boxed{31 bags}", 1),
]
TEXTS = [a for a, _ in ANSWERS]
HUMAN = [h for _, h in ANSWERS]


def test_confusion_by_hand():
    assert confusion([1, 1, 0, 0, 1], [1, 0, 1, 0, 1]) == {"tp": 2, "fp": 1, "fn": 1, "tn": 1}


def test_bad_lists():
    for a, b in [([], []), ([1], [1, 0])]:
        with pytest.raises(ValueError):
            confusion(a, b)


def test_precision_recall_f1():
    p, r, f = precision_recall_f1({"tp": 6, "fp": 2, "fn": 4, "tn": 8})
    assert (p, r) == pytest.approx((0.75, 0.6)) and f == pytest.approx(2 * 0.75 * 0.6 / 1.35)
    assert precision_recall_f1({"tp": 0, "fp": 0, "fn": 3, "tn": 1}) == (0.0, 0.0, 0.0)


def test_grade_the_loose_checker():
    said = [loose_checker(t, 31) for t in TEXTS]
    counts = confusion(said, HUMAN)
    assert counts == {"tp": 4, "fp": 3, "fn": 1, "tn": 4}
    assert undeserved_share(counts) == pytest.approx(3 / 7)


def test_the_holes_are_the_lists():
    said = [loose_checker(t, 31) for t in TEXTS]
    assert holes(TEXTS, said, HUMAN) == [TEXTS[1], TEXTS[4], TEXTS[9]]


def test_a_strict_checker_has_no_holes():
    strict = [1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0]
    counts = confusion(strict, HUMAN)
    p, r, _ = precision_recall_f1(counts)
    assert p == 1.0 and r == pytest.approx(3 / 5)
    assert holes(TEXTS, strict, HUMAN) == [] and undeserved_share(counts) == 0.0
