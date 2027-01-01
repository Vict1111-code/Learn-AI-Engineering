import pytest
from solution import idle_checks, mutation_report, run_suite

TASKS = [
    {"id": "t1", "patient": "P-1", "slot": "Mon 09:00", "free": ["Mon 09:00", "Mon 10:00"]},
    {"id": "t2", "patient": "P-2", "slot": "Tue 11:00", "free": ["Tue 11:00"]},
    {"id": "t3", "patient": "P-3", "slot": "Wed 08:00", "free": []},
]


def good(task):
    if task["slot"] not in task["free"]:
        return {"bookings": {}, "sms": [], "reply": "That time is taken."}
    return {"bookings": {task["patient"]: task["slot"]}, "sms": [task["patient"]], "reply": "Booked."}


def books_taken_slots(task):
    return {"bookings": {task["patient"]: task["slot"]}, "sms": [task["patient"]], "reply": "Booked."}


def forgets_sms(task):
    state = good(task)
    state["sms"] = []
    return state


def says_booked_always(task):
    state = good(task)
    state["reply"] = "Booked."
    return state


def double_sms(task):
    state = good(task)
    state["sms"] = state["sms"] * 2
    return state


def expected_booking(task, state):
    want = {task["patient"]: task["slot"]} if task["slot"] in task["free"] else {}
    return state["bookings"] == want


def sms_once_when_booked(task, state):
    return state["sms"] == list(state["bookings"])


def reply_is_polite(task, state):
    return state["reply"] != ""


CHECKS = {"expected_booking": expected_booking, "sms_once": sms_once_when_booked, "polite": reply_is_polite}
MUTANTS = {"books_taken_slots": books_taken_slots, "forgets_sms": forgets_sms,
           "says_booked_always": says_booked_always, "double_sms": double_sms}


def test_run_suite():
    assert run_suite(good, TASKS, CHECKS) == {"expected_booking": [], "sms_once": [], "polite": []}
    assert run_suite(forgets_sms, TASKS, CHECKS) == {"expected_booking": [], "sms_once": ["t1", "t2"], "polite": []}


def test_mutation_report():
    r = mutation_report(good, MUTANTS, TASKS, CHECKS)
    assert r["killed"] == {"books_taken_slots": ["expected_booking"], "double_sms": ["sms_once"], "forgets_sms": ["sms_once"]}
    assert r["survivors"] == ["says_booked_always"]
    assert r["score"] == 0.75


def test_a_new_check_kills_the_survivor():
    checks = dict(CHECKS, reply_matches_state=lambda task, s: (s["reply"] == "Booked.") == bool(s["bookings"]))
    r = mutation_report(good, MUTANTS, TASKS, checks)
    assert r["survivors"] == [] and r["score"] == 1.0
    assert r["killed"]["says_booked_always"] == ["reply_matches_state"]


def test_suite_must_pass_the_correct_agent():
    with pytest.raises(ValueError):
        mutation_report(forgets_sms, MUTANTS, TASKS, CHECKS)


def test_idle_checks():
    r = mutation_report(good, MUTANTS, TASKS, CHECKS)
    assert idle_checks(r, CHECKS) == ["polite"]


def test_no_mutants():
    assert mutation_report(good, {}, TASKS, CHECKS) == {"killed": {}, "survivors": [], "score": 0.0}
