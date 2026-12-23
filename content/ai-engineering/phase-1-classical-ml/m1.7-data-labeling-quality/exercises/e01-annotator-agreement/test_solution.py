import pytest
from solution import cohen_kappa, disagreements, percent_agreement


def test_percent_agreement():
    assert percent_agreement(["a", "b", "a", "a"], ["a", "b", "b", "a"]) == 0.75


def test_bad_input_is_refused():
    for a, b in (([], []), (["a"], ["a", "b"])):
        with pytest.raises(ValueError):
            percent_agreement(a, b)
        with pytest.raises(ValueError):
            cohen_kappa(a, b)


def test_kappa_by_hand():
    # a: 5 yes, 5 no. b: 6 yes, 4 no. Same label on 7 of 10. pe = .5*.6 + .5*.4 = .5
    a = ["y"] * 5 + ["n"] * 5
    b = ["y"] * 4 + ["n"] + ["y"] * 2 + ["n"] * 3
    assert cohen_kappa(a, b) == pytest.approx((0.7 - 0.5) / 0.5)


def test_perfect_chance_and_opposite():
    assert cohen_kappa(["a", "b", "c"], ["a", "b", "c"]) == pytest.approx(1)
    assert cohen_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]) == pytest.approx(0)
    assert cohen_kappa(["a", "b"], ["b", "a"]) == pytest.approx(-1)


def test_high_agreement_can_hide_a_low_kappa():
    a = ["normal"] * 90 + ["urgent"] * 5 + ["normal"] * 5
    b = ["normal"] * 90 + ["normal"] * 5 + ["urgent"] * 5
    assert percent_agreement(a, b) == 0.9
    assert cohen_kappa(a, b) < 0


def test_single_label_everywhere_is_not_a_division_by_zero():
    assert cohen_kappa(["a"] * 7, ["a"] * 7) == 1.0


def test_disagreements_are_counted_and_ordered():
    a = ["x", "x", "y", "x", "z", "x"]
    b = ["y", "y", "x", "z", "x", "x"]
    assert list(disagreements(a, b).items()) == [(("x", "y"), 2), (("x", "z"), 1), (("y", "x"), 1), (("z", "x"), 1)]
    assert disagreements(["x"], ["x"]) == {}
