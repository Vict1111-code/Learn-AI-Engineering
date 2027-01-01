from solution import align, keyword_misses, wer, words

REF = "Please deliver to 14 Allen Avenue, Ikeja, before 2 pm."


def test_words():
    assert words("Ikeja, 12:30!") == ["ikeja", "12", "30"]
    assert words("I'm at Yaba.") == ["i'm", "at", "yaba"]
    assert words("  ") == []


def test_perfect_and_one_substitution():
    assert align(REF, "please deliver to 14 allen avenue ikeja before 2 pm") == \
        {"substitutions": 0, "deletions": 0, "insertions": 0, "errors": 0, "ref_words": 10}
    a = align(REF, "Please deliver to 14 Allen Avenue, Ikoyi, before 2 pm.")
    assert a["substitutions"] == 1 and a["errors"] == 1 and wer(REF, "Please deliver to 14 Allen Avenue, Ikoyi, before 2 pm.") == 0.1


def test_deletion_and_insertion():
    dropped = align(REF, "Please deliver to Allen Avenue Ikeja before 2 pm")
    assert (dropped["deletions"], dropped["insertions"], dropped["substitutions"]) == (1, 0, 0)
    added = align(REF, "Please deliver to 14 Allen Avenue in Ikeja before 2 pm")
    assert (added["deletions"], added["insertions"], added["substitutions"]) == (0, 1, 0)


def test_mixed_errors():
    a = align("the rider is at yaba bus stop", "rider is at the yaba bust stop now")
    # "the" deleted at the start, "the" inserted before yaba, "bus" -> "bust", "now" inserted
    assert a == {"substitutions": 1, "deletions": 1, "insertions": 2, "errors": 4, "ref_words": 7}
    assert wer("the rider is at yaba bus stop", "rider is at the yaba bust stop now") == 0.571


def test_wer_can_pass_one_and_empty_cases():
    assert wer("yes", "yes yes yes") == 2.0
    assert wer("", "") == 0.0 and wer("", "hello") == 1.0
    assert wer("call me", "") == 1.0


def test_tie_break_prefers_substitution():
    a = align("a b", "b c")
    assert a["errors"] == 2 and (a["substitutions"], a["deletions"], a["insertions"]) == (2, 0, 0)


def test_keyword_misses():
    hyp = "Please deliver to 40 Allen Avenue, Ikoyi, before 2 pm."
    assert keyword_misses(REF, hyp, ["Ikeja", "14", "Allen", "Lekki"]) == ["Ikeja", "14"]
    assert keyword_misses("Ikeja Ikeja", "Ikeja", ["ikeja"]) == ["ikeja"]
    assert keyword_misses(REF, REF, ["Ikeja"]) == []
