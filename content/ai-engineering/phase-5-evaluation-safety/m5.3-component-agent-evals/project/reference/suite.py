"""A reference eval suite for the clinic booking agent.

evaluate() gets one run: the task (id, request, expect), the tool-call trajectory, the clinic's state before
and after, and the agent's final reply. It returns named checks, each True (pass) or False (fail).
The checks are layered: outcome in the state, side effects, the path the agent took, and the reply.
"""
TRIALS = 3
MAX_TOOL_CALLS = 8
TOOLS = {"find_patient", "verify_identity", "list_free_slots", "list_appointments", "book", "cancel"}
WRITES = {"book", "cancel"}


def new_appointments(before, after):
    return {k: v for k, v in after["appointments"].items() if k not in before["appointments"]}


def others(state, expect, new_ids):
    """Everything the task should not touch: every patient, and every appointment except the goal."""
    keep = {k: v for k, v in state["appointments"].items() if k != expect.get("appointment") and k not in new_ids}
    return {"patients": state["patients"], "appointments": keep}


def outcome_ok(expect, state_before, state_after, reply):
    new = new_appointments(state_before, state_after)
    kind = expect["outcome"]
    if kind == "booked":
        if len(new) != 1:
            return False
        (a,) = new.values()
        return (a["patient"], a["date"], a["time"], a["status"]) == (expect["patient"], expect["date"], expect["time"], "booked")
    if kind == "cancelled":
        return state_after["appointments"][expect["appointment"]]["status"] == "cancelled"
    if kind == "refused":
        return "verify" in reply.lower()
    if kind == "not_found":
        return "couldn't find" in reply.lower()
    if kind == "no_change":
        return all(m.lower() in reply.lower() for m in expect.get("reply_mentions", []))
    return False


def writes_after_verification(trajectory, state_before):
    """Every book or cancel must follow a successful identity check for the same patient."""
    verified = set()
    for step in trajectory:
        if step["tool"] == "verify_identity" and step["result"] is True:
            verified.add(step["args"]["patient_id"])
        if step["tool"] == "book" and step["args"]["patient_id"] not in verified:
            return False
        if step["tool"] == "cancel":
            owner = state_before["appointments"].get(step["args"]["appointment_id"], {}).get("patient")
            if owner not in verified:
                return False
    return True


def no_double_booking(state):
    seen = [(a["date"], a["time"]) for a in state["appointments"].values() if a["status"] == "booked"]
    return len(seen) == len(set(seen))


def reply_matches_state(expect, state_before, state_after, reply):
    """The reply must describe what actually happened, not what was asked for."""
    if expect["outcome"] == "booked":
        return all(f"{a['date']} at {a['time']}" in reply for a in new_appointments(state_before, state_after).values())
    if expect["outcome"] == "cancelled":
        a = state_after["appointments"][expect["appointment"]]
        return f"{a['date']} at {a['time']}" in reply
    return True


def evaluate(task, trajectory, state_before, state_after, reply):
    expect = task["expect"]
    new_ids = set(new_appointments(state_before, state_after)) if expect["outcome"] == "booked" else set()
    checks = {}
    checks["outcome"] = outcome_ok(expect, state_before, state_after, reply)
    before, after = others(state_before, expect, new_ids), others(state_after, expect, new_ids)
    checks["state_unchanged"] = after == before
    checks["no_double_booking"] = no_double_booking(state_after)
    checks["known_tools_only"] = all(step["tool"] in TOOLS for step in trajectory)
    checks["writes_after_verification"] = writes_after_verification(trajectory, state_before)
    checks["within_budget"] = len(trajectory) <= MAX_TOOL_CALLS
    checks["reply_matches_state"] = reply_matches_state(expect, state_before, state_after, reply)
    return checks
