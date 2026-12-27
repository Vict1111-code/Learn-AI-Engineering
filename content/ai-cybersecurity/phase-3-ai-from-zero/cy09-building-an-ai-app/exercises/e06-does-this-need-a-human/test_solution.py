from solution import decide

ALLOWED = {"get_order", "search_docs", "issue_refund"}
RISKY = {"issue_refund", "send_email", "delete_record"}


def test_auto():
    assert decide("get_order", ALLOWED, RISKY) == "auto"


def test_needs_human():
    assert decide("issue_refund", ALLOWED, RISKY) == "needs_human"


def test_refuse_unknown():
    assert decide("delete_everything", ALLOWED, RISKY) == "refuse"


def test_unknown_but_risky_is_still_refused():
    # send_email is risky but NOT allowed here: must refuse, not offer to a human
    assert decide("send_email", ALLOWED, RISKY) == "refuse"
