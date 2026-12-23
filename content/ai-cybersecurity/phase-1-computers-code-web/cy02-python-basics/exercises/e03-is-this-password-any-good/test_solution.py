from solution import password_problem

COMMON = ["password", "123456", "Qwerty"]


def test_length_edge():
    assert password_problem("a" * 14, "ngozi", COMMON) == "too short"
    assert password_problem("a" * 15, "ngozi", COMMON) is None


def test_username_inside():
    assert password_problem("i-am-NGOZI-the-nurse", "ngozi", COMMON) == "contains the username"
    assert password_problem("i-am-ngozi-the-nurse", "Ngozi", COMMON) == "contains the username"


def test_common_words_inside():
    assert password_problem("my-PassWord-is-very-long", "bello", COMMON) == "contains a common password"
    assert password_problem("qwertyqwertyqwerty", "bello", COMMON) == "contains a common password"


def test_first_problem_wins():
    assert password_problem("password", "password", COMMON) == "too short"
    assert password_problem("bello-password-2027", "bello", COMMON) == "contains the username"


def test_a_long_simple_phrase_is_fine():
    assert password_problem("four tired goats sing", "bello", COMMON) is None


def test_old_rules_are_not_needed():
    assert password_problem("alllowercaseletters", "bello", COMMON) is None


def test_empty_username_does_not_refuse_everything():
    assert password_problem("four tired goats sing", "", COMMON) is None
