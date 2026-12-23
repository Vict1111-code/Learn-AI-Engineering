def test_a_good_password(check):
    assert check("four tired goats sing", "ngozi") is None


def test_length_edge(check):
    assert check("a" * 14, "ngozi") == "too short"
    assert check("a" * 15, "ngozi") is None


def test_username_inside(check):
    assert check("the-nurse-ngozi-2027", "ngozi") == "contains the username"


def test_capitals_do_not_help(check):
    assert check("the-nurse-NGOZI-2027", "ngozi") == "contains the username"
    assert check("the-nurse-ngozi-2027", "Ngozi") == "contains the username"


def test_nothing(check):
    assert check("", "ngozi") == "too short"
    assert check("four tired goats sing", "") is None


def test_too_short_comes_first(check):
    assert check("ngozi", "ngozi") == "too short"
