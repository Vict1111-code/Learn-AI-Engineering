from solution import decide

RISKY = {"send_email", "delete", "pay"}


def test_flagged_refused_even_if_safe():
    assert decide("lookup", True, RISKY) == "refuse"


def test_flagged_refused_even_if_risky():
    assert decide("pay", True, RISKY) == "refuse"


def test_risky_goes_to_human():
    assert decide("send_email", False, RISKY) == "human"


def test_safe_runs_auto():
    assert decide("lookup", False, RISKY) == "auto"
