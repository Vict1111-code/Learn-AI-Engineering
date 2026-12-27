from solution import problems

ADVISORIES = {
    ("requests", "2.31.0"): "CVE-made-up: leaks headers on redirect",
    ("leftpad", "1.0.0"): "package was taken over, remove it",
}


def test_flags_exact_match():
    installed = {"flask": "3.1.0", "leftpad": "1.0.0"}
    assert problems(installed, ADVISORIES) == [("leftpad", "1.0.0", "package was taken over, remove it")]


def test_safe_version_is_not_flagged():
    # requests 2.31.0 is bad, but we ship 2.32.0: must NOT be flagged
    installed = {"requests": "2.32.0"}
    assert problems(installed, ADVISORIES) == []


def test_note_is_carried_through():
    installed = {"requests": "2.31.0"}
    assert problems(installed, ADVISORIES) == [("requests", "2.31.0", "CVE-made-up: leaks headers on redirect")]


def test_clean_tree():
    assert problems({"flask": "3.1.0"}, ADVISORIES) == []


def test_sorted():
    installed = {"requests": "2.31.0", "leftpad": "1.0.0"}
    assert problems(installed, ADVISORIES) == [
        ("leftpad", "1.0.0", "package was taken over, remove it"),
        ("requests", "2.31.0", "CVE-made-up: leaks headers on redirect"),
    ]
