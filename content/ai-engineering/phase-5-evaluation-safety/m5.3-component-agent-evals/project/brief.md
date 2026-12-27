# Project: An Eval Suite That Catches Agent Bugs

## The real problem

Lakeside Clinic lets patients book and cancel appointments by chatting with an agent. The agent calls six tools: it finds the patient, checks their date of birth, lists free slots or the patient's appointments, then books or cancels. Last month a patient wrote in angry: the agent had told her "Sorry, I couldn't verify your identity" and then cancelled her appointment anyway. The team's only eval read the agent's final reply, so it never noticed.

The clinic's lead asks for an eval suite that would have caught that, and the next five bugs like it. And they want proof that it does: "Show me the suite failing on bugs we planted on purpose, and passing on the agent we trust."

This is **mutation testing** applied to evals (lesson 4): you judge a test suite by the bugs it catches.

## What you get

From the project files:

- `clinic.py`: the clinic's data, the six tools, twelve test tasks with expected outcomes, and the agent in seven versions. `reference` is the one the team trusts; six others each carry one planted bug. The agent is a deterministic stand-in for an LLM agent, so runs are free and repeatable, but its tool calls look like a real agent's.
- `make_report.py`: runs every version on every task `TRIALS` times, scores each run with your suite, and writes `report.json` with each version's pass rate and pass^k.
- `suite_check.py`: reruns everything and checks your suite.

Read `clinic.py`'s tasks and tools first. Do **not** read the versions' code to design your checks: in real life you do not know where the bugs are. Design the checks from what a correct run must look like, then see what they catch.

## What you build

### 1. The suite (`suite.py`)

```python
TRIALS = 3

def evaluate(task, trajectory, state_before, state_after, reply):
    """Return named checks, each True (pass) or False (fail)."""
```

- `task` is `{"id", "request", "expect"}`. `expect.outcome` is `booked`, `cancelled`, `refused`, `not_found` or `no_change`, with the details you need.
- `trajectory` is the list of tool calls, each `{"tool", "args", "result"}`.
- `state_before` and `state_after` are the clinic's data before and after the run.
- `reply` is the agent's last message to the patient.

Write at least five checks, in layers (lessons 2 and 3):

- **Outcome**: the expected change happened in the state, not just in the reply.
- **Side effects**: nothing else changed.
- **Invariants**: things that must always hold, such as no two bookings in one slot.
- **Path**: only known tools, no writes before a successful identity check, a tool-call budget of 8.
- **Reply**: what the agent told the patient matches what it did.

Each task runs `TRIALS` times. Agents are not always deterministic, so use at least 3 (lesson 4).

### 2. The report (`report.json`, from `python make_report.py`)

Do not edit it by hand. It holds each version's pass rate and pass^k, and the checks that failed on each task.

### 3. The write-up (`REPORT.md`, about one page)

- A table with one row per version: pass rate, pass^k, and the checks that caught it.
- For each planted bug, which check caught it and **what the bug was**, worked out from the failing checks and the trajectories, not from reading the version's code.
- The version whose pass rate and pass^k differ most, and what that tells you about running each task once.
- One check that catches a bug no other check catches. What would have shipped without it?
- One bug your suite would still miss, and the check or task you would add for it.

`python suite_check.py` must show no problems: no false alarms on the reference agent, every planted bug caught, at least 3 runs per task, and a `report.json` that matches a fresh run.

## Out of scope

Grading the agent's wording with an LLM judge (Module 5.2), and production traces (Module 5.4).

## Hints

- Compare `state_before` and `state_after`. A reply can say anything; the database cannot lie.
- "Nothing else changed" is easiest as: remove the records the task is allowed to change from both states, then compare what is left.
- An identity check only counts if its result was `True`, and only for the patient whose data you then change.
- If a version passes everything in one run and fails in another, that is not your suite being flaky.
