import pytest
from solution import check, duplicate_line_share, stopword_share, top_bigram_share, words

STOP = {"the", "of", "and", "to", "a", "in", "is", "that", "it", "for", "on", "with"}
PROSE = (
    "The market in Kano opened early on Monday, and traders said that the price of rice had fallen for the "
    "first time in a month. Many buyers came from nearby towns to stock up before the holiday. One trader, who "
    "has sold grain in the same stall for twenty years, said the drop was small but welcome. Transport costs are "
    "still high, and several sellers worry that the fall will not last into the new year."
)
SPAM = "cheap phones lagos cheap phones abuja cheap phones kano best price cheap phones " * 6
BANNER = "\n".join(["Click here to read more"] * 8 + ["Breaking: heavy rain in Port Harcourt"])


def test_words():
    assert words("The PRICE of ₦500 rice!") == ["the", "price", "of", "500", "rice"]
    assert words("...") == []


def test_stopword_share():
    assert stopword_share("the price of rice", STOP) == 0.5
    assert stopword_share(PROSE, STOP) > 0.15
    assert stopword_share(SPAM, STOP) == 0.0 and stopword_share("", STOP) == 0.0


def test_duplicate_lines():
    assert duplicate_line_share(BANNER) == pytest.approx(7 / 9)
    assert duplicate_line_share("a\n\n  a  \nb") == pytest.approx(1 / 3)
    assert duplicate_line_share(PROSE) == 0.0 and duplicate_line_share("\n \n") == 0.0


def test_top_bigram():
    assert top_bigram_share("cheap phones cheap phones") == pytest.approx(2 / 3)
    assert top_bigram_share(SPAM) > 0.3
    assert top_bigram_share(PROSE) < 0.05
    assert top_bigram_share("alone") == 0.0


def test_check_keeps_prose():
    assert check(PROSE, STOP) == (True, [])


def test_check_gives_reasons():
    keep, reasons = check(SPAM, STOP)
    assert not keep and reasons == ["too few stop words", "repeated phrase"]
    keep, reasons = check(BANNER, STOP)
    assert reasons == ["too short", "repeated lines"]
    assert check(PROSE, STOP, min_words=500) == (False, ["too short"])
