from solution import in_scope

SCOPE = {"app.lab.test", "api.lab.test"}
START, END = "2027-01-10", "2027-01-20"


def test_allowed_in_range():
    assert in_scope("app.lab.test", SCOPE, "2027-01-15", START, END) is True
    assert in_scope("api.lab.test", SCOPE, "2027-01-10", START, END) is True
    assert in_scope("app.lab.test", SCOPE, "2027-01-20", START, END) is True


def test_out_of_scope_target():
    assert in_scope("mail.lab.test", SCOPE, "2027-01-15", START, END) is False
    assert in_scope("bank.example.com", SCOPE, "2027-01-15", START, END) is False


def test_out_of_range_day():
    assert in_scope("app.lab.test", SCOPE, "2027-01-09", START, END) is False
    assert in_scope("app.lab.test", SCOPE, "2027-01-21", START, END) is False


def test_closed_by_default():
    assert in_scope("app.lab.test", set(), "2027-01-15", START, END) is False
