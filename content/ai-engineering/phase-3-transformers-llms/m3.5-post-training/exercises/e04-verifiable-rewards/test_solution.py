from fractions import Fraction

import pytest
from solution import correct, extract_answer, group_advantages, pass_at_k, reward, to_number, well_formed

GOOD = "<think>3 bags of 12 is 36, minus 5 sold.</think> The farmer has \\boxed{31} bags."


def test_extract_answer():
    assert extract_answer(GOOD) == "31"
    assert extract_answer("\\boxed{2} no, \\boxed{ 3 }") == "3"
    assert extract_answer("\\boxed{\\frac{1}{2}}") == "\\frac{1}{2}"
    for bad in ("31", "\\boxed{}", "\\boxed{  }", "\\boxed{3", "\\boxed{1} and \\boxed{2"):
        assert extract_answer(bad) is None


def test_to_number():
    assert to_number("31") == 31 and to_number(" 1,250 ") == 1250 and to_number("$12") == 12
    assert to_number("-0.5") == Fraction(-1, 2) and to_number("3/4") == to_number("\\frac{3}{4}") == Fraction(3, 4)
    assert to_number("0.1") + to_number("0.2") == to_number("0.3")
    for bad in ("31 or 32", "abc", "", "1/0", "1e5", "3.", "--2"):
        assert to_number(bad) is None


def test_correct():
    assert correct(GOOD, 31) and correct(GOOD, "31.0") and not correct(GOOD, 30)
    assert correct("\\boxed{0.75}", "3/4") and correct("\\boxed{ Abuja }", "abuja")
    assert not correct("\\boxed{31 or 32}", 31) and not correct("no answer", 31)


def test_well_formed():
    assert well_formed(GOOD)
    for bad in ("The answer is \\boxed{31}", "<think>a</think>", "<think>\\boxed{31}</think> \\boxed{31}",
                "</think><think>a \\boxed{31}", "<think>a</think> \\boxed{31} \\boxed{32}", "<think><think>a</think> \\boxed{1}"):
        assert not well_formed(bad), bad


def test_reward():
    assert reward(GOOD, 31) == 1.0 and reward(GOOD, 30) == 0.1 and reward("\\boxed{31}", 31) == 0.0


def test_group_advantages():
    a = group_advantages([1, 0, 0, 1])
    assert a == pytest.approx([1, -1, -1, 1], abs=1e-5)
    assert group_advantages([1, 1, 1]) == [0, 0, 0] and group_advantages([0.1, 0.1]) == [0, 0]
    b = group_advantages([1, 0, 0, 0])
    assert b[0] == pytest.approx(3 ** 0.5, abs=1e-4) and sum(b) == pytest.approx(0, abs=1e-9)


def test_pass_at_k():
    assert pass_at_k(10, 0, 3) == 0 and pass_at_k(10, 10, 1) == 1 and pass_at_k(10, 3, 1) == pytest.approx(0.3)
    assert pass_at_k(5, 2, 2) == pytest.approx(1 - 3 / 10) and pass_at_k(5, 3, 3) == 1.0
    assert pass_at_k(200, 20, 10) == pytest.approx(1 - 0.9 ** 10, abs=0.02)
