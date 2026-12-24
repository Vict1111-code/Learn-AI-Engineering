import pytest
from solution import absolute_and_relative, difference_is_clear, first_size_that_helps, gains, standard_error

# GSM8K accuracy (%) from appendix table 2 of Wei et al. (2022): standard prompting, then chain of thought.
ROWS = [
    ("UL2", "20B", 4.1, 4.4),
    ("LaMDA", "420M", 2.6, 0.4), ("LaMDA", "2B", 3.6, 1.9), ("LaMDA", "8B", 3.2, 1.6), ("LaMDA", "68B", 5.7, 8.2), ("LaMDA", "137B", 6.5, 14.3),
    ("GPT", "350M", 2.2, 0.5), ("GPT", "1.3B", 2.4, 0.5), ("GPT", "6.7B", 4.0, 2.4), ("GPT", "175B", 15.6, 46.9),
    ("PaLM", "8B", 4.9, 4.1), ("PaLM", "62B", 9.6, 29.9), ("PaLM", "540B", 17.9, 56.9),
]


def test_gains():
    g = gains(ROWS)
    assert len(g) == 13 and g[0] == ("UL2", "20B", 0.3) and g[1] == ("LaMDA", "420M", -2.2)
    assert ("PaLM", "540B", 39.0) in g and ("GPT", "175B", 31.3) in g
    assert sum(1 for _, _, x in g if x < 0) == 7


def test_where_it_starts_to_help():
    assert first_size_that_helps(ROWS, "LaMDA") == "68B"
    assert first_size_that_helps(ROWS, "GPT") == "175B"
    assert first_size_that_helps(ROWS, "PaLM") == "62B"
    assert first_size_that_helps(ROWS, "UL2") == "20B"
    assert first_size_that_helps(ROWS, "UL2", margin=1.0) is None
    assert first_size_that_helps(ROWS, "LaMDA", margin=5.0) == "137B"
    assert first_size_that_helps(ROWS, "Gemini") is None


def test_standard_error():
    assert standard_error(50, 1319) == pytest.approx(1.377, abs=0.001)
    assert standard_error(56.9, 1319) == pytest.approx(1.364, abs=0.001)
    assert standard_error(0, 100) == 0 and standard_error(100, 100) == 0


def test_which_differences_are_clear():
    assert difference_is_clear(17.9, 56.9) and difference_is_clear(15.6, 46.9)
    assert not difference_is_clear(4.1, 4.4) and not difference_is_clear(4.9, 4.1)
    assert difference_is_clear(5.7, 8.2)
    assert not difference_is_clear(5.7, 8.2, n=500)


def test_absolute_and_relative():
    assert absolute_and_relative(17.9, 56.9) == (39.0, 3.18)
    assert absolute_and_relative(2.6, 0.4) == (-2.2, 0.15)
