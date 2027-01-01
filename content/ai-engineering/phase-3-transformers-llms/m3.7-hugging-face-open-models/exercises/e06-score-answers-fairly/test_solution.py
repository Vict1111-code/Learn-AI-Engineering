import pytest
from solution import exact_match, normalize, score, token_f1


def test_normalize():
    assert normalize("  The capital is ABUJA! ") == "capital is abuja"
    assert normalize("An apple, a day.") == "apple day"
    assert normalize("theory and anthem") == "theory and anthem", "only whole words are articles"
    assert normalize("...") == ""


def test_exact_match():
    assert exact_match("Abuja.", ["Abuja"]) == 1.0
    assert exact_match("the Niger", ["River Niger", "Niger"]) == 1.0
    assert exact_match("Lagos, not Abuja", ["Abuja"]) == 0.0


def test_token_f1_by_hand():
    assert token_f1("The capital is Abuja", "Abuja") == pytest.approx(2 * (1 / 3) * 1 / (1 / 3 + 1))
    assert token_f1("Lagos", "Abuja") == 0.0
    assert token_f1("the", "a") == 1.0, "both are empty after normalising"
    assert token_f1("", "Abuja") == 0.0


def test_repeats_are_counted_once_each():
    assert token_f1("yam yam yam", "yam") == pytest.approx(0.5)


def test_score_two_models():
    truths = [["Abuja"], ["Niger", "River Niger"], ["36"], ["Lagos"]]
    a = ["Abuja.", "the River Niger", "36 states", "Lagos"]
    b = ["The capital is Abuja", "Benue", "There are 36 states in Nigeria", "lagos"]
    sa, sb = score(a, truths), score(b, truths)
    assert sa["exact_match"] == 0.75 and sb["exact_match"] == 0.25
    assert sa["f1"] == pytest.approx((1 + 1 + 2 / 3 + 1) / 4)
    assert sb["f1"] == pytest.approx((0.5 + 0 + 2 * (1 / 6) / (1 / 6 + 1) + 1) / 4)


def test_bad_lists():
    for p, t in [([], []), (["a"], [["a"], ["b"]])]:
        with pytest.raises(ValueError):
            score(p, t)
