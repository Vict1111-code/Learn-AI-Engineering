import pytest
from solution import breaking_removals, capabilities, has_trifecta, missing_legs, risky_sessions

TOOLS = {
    "read_orders": {"private_data"},
    "read_ticket": {"untrusted_input"},
    "browse_web": {"untrusted_input", "external_comms"},
    "send_email": {"external_comms"},
    "search_faq": set(),
    "crm_notes": {"private_data", "untrusted_input"},
}


def test_capabilities():
    assert capabilities(["read_orders", "browse_web"], TOOLS) == {"private_data", "untrusted_input", "external_comms"}
    assert capabilities([], TOOLS) == set()
    with pytest.raises(ValueError):
        capabilities(["delete_all"], TOOLS)


def test_missing_legs():
    assert missing_legs(["read_orders", "read_ticket"], TOOLS) == ["external_comms"]
    assert missing_legs(["search_faq"], TOOLS) == ["private_data", "untrusted_input", "external_comms"]


def test_has_trifecta():
    assert has_trifecta(["read_orders", "read_ticket", "send_email"], TOOLS)
    assert has_trifecta(["crm_notes", "send_email"], TOOLS)
    assert not has_trifecta(["read_orders", "search_faq", "send_email"], TOOLS)


def test_breaking_removals():
    assert breaking_removals(["read_orders", "read_ticket", "browse_web", "search_faq"], TOOLS) == ["browse_web", "read_orders"]
    assert breaking_removals(["crm_notes", "read_orders", "send_email", "browse_web"], TOOLS) == []
    assert breaking_removals(["read_orders"], TOOLS) == []


def test_risky_sessions():
    sessions = {
        "s3": ["read_orders", "browse_web"],
        "s1": ["search_faq", "send_email"],
        "s2": ["crm_notes", "send_email", "read_orders"],
        "s4": ["read_ticket", "read_orders"],
    }
    assert risky_sessions(sessions, TOOLS) == ["s2", "s3"]
