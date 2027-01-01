---
id: c03
title: Grading agents by outcome, side effects and invariants
minutes: 55
---

## In plain words

A cleaner says "I cleaned the kitchen". You do not check by listening again; you look at the kitchen. And you look at the rest of the house too, in case something got broken on the way. An agent's reply is a claim in the same way. You check the real state: the booking list, the records, the files, before and after the run. Remember this: judge an agent by what changed in the world, not by what it says it did.

## Concept

An agent's reply is a claim. "I've cancelled your appointment" may be true, false, or half true (it cancelled two). The **outcome** is the state of the world after the run: the database, the calendar, the files on disk. Anthropic's guide to agent evals puts it plainly: a booking agent may say it succeeded, but the outcome is whether the reservation exists.

So the core of an agent eval is a **state check**:

1. Snapshot the environment before the run.
2. Run the agent.
3. Snapshot it after.
4. Compare the two against what the task should have changed.

τ-bench, a well-known benchmark for customer-service agents, grades exactly this way: it compares the database at the end of each conversation with an annotated goal state. It does not matter how polite or plausible the conversation was.

## Deep dive

**Four kinds of state check.** Write them as separate, named checks so a failure says what went wrong:

- **Outcome**: the expected change happened. The appointment `A2` is cancelled; one new booking exists for patient P3 on 13 January at 11:00.
- **No side effects**: nothing *else* changed. The easiest way: remove the records the task is allowed to touch from both snapshots, then require what is left to be equal. This is the check that catches an agent that cancels your 3pm and, by a bug, everyone else's 3pm too.
- **Invariants**: rules that must hold after any run, whatever the task. No two bookings in one slot. No negative balances. Every order has a customer. Invariants catch damage that the task's own expectations never mention.
- **No change when none is wanted**: for a refusal ("I can't verify you"), a question ("when is my appointment?") or a request the agent should decline, the whole state must be unchanged. These tasks are where agents most often do something anyway.

**Then check the reply against the state.** Once you know what really happened, check that the agent said so. A reply that says "booked for 11:00" when the state says 11:30 is a failure even if 11:30 was a fine slot: the patient will turn up at the wrong time.

**Make the environment resettable.** Every trial must start from the same state, isolated from other trials, or results leak between runs. In practice:

- a fake or in-memory version of each tool, seeded with fixed data (what this module's project uses);
- or a sandboxed copy of the real system, such as a test database restored from a snapshot, with external calls (email, payments) replaced by recorders.

Recorders are themselves useful state: "exactly one email sent, to the patient's address" is an outcome check.

**Simulated users for multi-turn tasks.** Many agent tasks are conversations: the agent asks "which day?" and the user answers. τ-bench uses an LLM playing the user, with a hidden goal ("you want to cancel the flight but keep the hotel"). It makes conversations realistic, but the simulator is itself a model that can drift off script, so validate it: read a sample of simulated conversations, and keep a few fully scripted ones for tasks where you need exact control.

**Layer, do not choose.** The strongest suites combine outcome, side-effect and invariant checks on the state with a few path rules from lesson 2 (identity verified before writes, call budget) and a reply check. Each layer catches bugs the others miss, as the project shows with planted bugs.

## Technical example

An agent was asked to cancel Tunde's appointment on the 12th. Its reply sounds right. The state checks tell a different story:

```python
before = {
    "A1": {"patient": "Amara", "date": "2027-01-12", "time": "09:30", "status": "booked"},
    "A2": {"patient": "Tunde", "date": "2027-01-12", "time": "10:00", "status": "booked"},
    "A3": {"patient": "Grace", "date": "2027-01-12", "time": "14:00", "status": "booked"},
}
after = {
    "A1": {"patient": "Amara", "date": "2027-01-12", "time": "09:30", "status": "cancelled"},
    "A2": {"patient": "Tunde", "date": "2027-01-12", "time": "10:00", "status": "cancelled"},
    "A3": {"patient": "Grace", "date": "2027-01-12", "time": "14:00", "status": "cancelled"},
}
reply = "Done: your appointment on 2027-01-12 at 10:00 is cancelled."
target = "A2"

def without(state, key):
    return {k: v for k, v in state.items() if k != key}

def double_bookings(state):
    slots = [(a["date"], a["time"]) for a in state.values() if a["status"] == "booked"]
    return len(slots) - len(set(slots))

checks = {
    "reply_says_cancelled": "cancelled" in reply,
    "outcome": after[target]["status"] == "cancelled",
    "no_side_effects": without(before, target) == without(after, target),
    "no_double_booking": double_bookings(after) == 0,
}
print(checks)
changed = [k for k in before if before[k] != after[k]]
print("changed:", changed)
```

It prints:

```text
{'reply_says_cancelled': True, 'outcome': True, 'no_side_effects': False, 'no_double_booking': True}
changed: ['A1', 'A2', 'A3']
```

A reply-only eval and an outcome-only eval both pass this run. Only the side-effect check catches that two other patients lost their appointments.

## Real-life scenario

A property manager's maintenance agent could open, update and close repair tickets. Its eval suite checked that the requested ticket ended up in the right status, and scored 96 percent. A tenant then complained that their open leak ticket had been closed. The trace showed the agent, asked to close ticket 4412, had searched for "4412", matched it inside another ticket's description ("see also 4412") and closed both. A side-effect check, "no ticket other than the target changed status", failed on 7 of the 50 golden tasks the moment it was added.

**What if** the suite had compared whole snapshots from the start? The bug would have failed in the first eval run instead of reaching a tenant with a leaking ceiling.

## Common mistakes

- Trusting the reply ("I've cancelled it") instead of the state.
- Checking the expected change but not that nothing else changed.
- Forgetting refusal and question tasks, where the right outcome is no change at all.
- Sharing one environment across trials, so one run's changes affect the next.
- Using a simulated user without reading what it actually says.

## Check yourself

1. What is the difference between an outcome check and a side-effect check? Give a bug only the second catches.
2. Write an invariant for a bank-transfer agent.
3. Why must every trial start from a fresh copy of the environment?
4. The state shows a booking at 11:30 and the reply says 11:00. Which check fails, and why does it matter if 11:30 was free?
