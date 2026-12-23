from solution import summarise


def events(text, address="203.0.113.9"):
    """F is a failure, A is an accepted login."""
    return [{"result": {"F": "failed", "A": "accepted"}[c], "user": "root", "address": address} for c in text]


def test_break_in():
    assert summarise(events("FFFFFFA")) == {"203.0.113.9": {"failed": 6, "got_in": True}}


def test_tired_nurse():
    assert summarise(events("FFA", "192.168.1.20")) == {"192.168.1.20": {"failed": 2, "got_in": False}}


def test_the_edge():
    assert summarise(events("FFFFA"))["203.0.113.9"]["got_in"] is False
    assert summarise(events("FFFFFA"))["203.0.113.9"]["got_in"] is True


def test_order_matters():
    assert summarise(events("AFFFFFF")) == {"203.0.113.9": {"failed": 6, "got_in": False}}


def test_a_later_failure_does_not_clean_him():
    assert summarise(events("FFFFFAFF")) == {"203.0.113.9": {"failed": 7, "got_in": True}}


def test_early_success_then_break_in():
    assert summarise(events("AFFFFFA"))["203.0.113.9"]["got_in"] is True


def test_addresses_are_kept_apart():
    mixed = [e for pair in zip(events("FFFFF"), events("AAAAA", "192.168.1.31")) for e in pair]
    assert summarise(mixed) == {"203.0.113.9": {"failed": 5, "got_in": False}, "192.168.1.31": {"failed": 0, "got_in": False}}


def test_another_limit_and_nothing():
    assert summarise(events("FFA"), limit=2)["203.0.113.9"]["got_in"] is True
    assert summarise([]) == {}
