import unicodedata

from solution import broken_round_trips, classic_clean, collisions, strip_marks, strip_punctuation

HOE, HUSBAND, VEHICLE = "ọkọ́", "ọkọ", "ọkọ̀"


def test_strip_punctuation():
    assert strip_punctuation("Remove, this from .? the sentence !!!!") == "Remove this from  the sentence "
    assert strip_punctuation("₦5,000 — ọ̀rẹ́!") == "₦5000 — ọ̀rẹ́"
    assert strip_punctuation("") == ""


def test_strip_marks():
    assert strip_marks(HOE) == "oko" and strip_marks(HUSBAND) == "oko" and strip_marks(VEHICLE) == "oko"
    assert strip_marks("café") == "cafe" and strip_marks("maize") == "maize"
    assert strip_marks(unicodedata.normalize("NFD", "Ọlá")) == "Ola"


def test_classic_clean():
    stop = {"the", "a", "is", "ni"}
    assert classic_clean("The hoe is a TOOL.", stop) == ["hoe", "tool"]
    assert classic_clean("Ọkọ́ ni!", stop) == ["oko"]
    assert classic_clean("   ", stop) == []


def test_collisions_find_the_three_words():
    found = collisions([HOE, HUSBAND, VEHICLE, "ilé"], strip_marks)
    assert found == {"oko": sorted([HOE, HUSBAND, VEHICLE])}


def test_collisions_ignore_plain_repeats():
    assert collisions(["ade", "ade", "bola"], str.lower) == {}
    assert collisions(["Ade", "ade", "ADE", "bola"], str.lower) == {"ade": ["ADE", "Ade", "ade"]}


def test_round_trips():
    texts = ["Ọkọ́ mi", "plain", "A, b"]
    lossy = lambda t: classic_clean(t, set())
    assert broken_round_trips(texts, lossy, " ".join) == [0, 2]
    as_bytes = lambda t: list(t.encode("utf-8"))
    back = lambda ids: bytes(ids).decode("utf-8")
    assert broken_round_trips(texts, as_bytes, back) == []
