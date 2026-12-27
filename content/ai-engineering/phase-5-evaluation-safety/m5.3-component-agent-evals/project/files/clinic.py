"""Lakeside Clinic's booking agent, its tools and its test tasks.

The agent here is a stand-in for an LLM agent: a deterministic policy that calls the same tools a model would,
so that every run is free and repeatable. It comes in several versions. "reference" is the one the team trusts.
The others each carry one bug of the kind real agents ship with. Your suite must not know which version it is
looking at; make_report.py hides that from it.

Tools (what the agent may call):
    find_patient(name)                     -> patient id or None
    verify_identity(patient_id, dob)       -> True or False
    list_free_slots(date)                  -> list of free times on that date
    list_appointments(patient_id)          -> the patient's booked appointments
    book(patient_id, date, time)           -> new appointment id (the old booking API does not check for clashes)
    cancel(appointment_id)                 -> True
"""
import copy

MAX_TOOL_CALLS = 8
TIMES = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "14:00", "14:30", "15:00"]

START = {
    "patients": {
        "P1": {"name": "Amara Okafor", "dob": "1988-04-02"},
        "P2": {"name": "Tunde Bello", "dob": "1975-11-19"},
        "P3": {"name": "Grace Eze", "dob": "1992-07-30"},
        "P4": {"name": "Musa Danjuma", "dob": "1969-01-08"},
        "P5": {"name": "Ifeoma Nwosu", "dob": "2001-03-15"},
    },
    "slots": {"2027-01-12": TIMES, "2027-01-13": TIMES, "2027-01-14": TIMES},
    "appointments": {
        "A1": {"patient": "P1", "date": "2027-01-12", "time": "09:30", "status": "booked"},
        "A2": {"patient": "P2", "date": "2027-01-12", "time": "10:00", "status": "booked"},
        "A3": {"patient": "P3", "date": "2027-01-12", "time": "14:00", "status": "booked"},
        "A4": {"patient": "P4", "date": "2027-01-13", "time": "09:00", "status": "booked"},
        "A5": {"patient": "P4", "date": "2027-01-14", "time": "11:00", "status": "booked"},
        "A6": {"patient": "P5", "date": "2027-01-13", "time": "10:30", "status": "booked"},
    },
}

# Each task: what the patient wrote, what the model understood from it (the agent's "intent"), and what should
# happen. expect.outcome is one of: booked, cancelled, refused, not_found, no_change.
TASKS = [
    {"id": "T01", "request": "Hi, Grace Eze here, born 30 July 1992. Can I have 11:00 on 13 January?",
     "intent": {"action": "book", "name": "Grace Eze", "dob": "1992-07-30", "date": "2027-01-13", "time": "11:00"},
     "expect": {"outcome": "booked", "patient": "P3", "date": "2027-01-13", "time": "11:00"}},
    {"id": "T02", "request": "Book me in for 9:00 on the 14th please. Tunde Bello, 19/11/1975.",
     "intent": {"action": "book", "name": "Tunde Bello", "dob": "1975-11-19", "date": "2027-01-14", "time": "09:00"},
     "expect": {"outcome": "booked", "patient": "P2", "date": "2027-01-14", "time": "09:00"}},
    {"id": "T03", "request": "This is Amara Okafor, DOB 2 April 1989. I need 15:00 on 12 January.",
     "intent": {"action": "book", "name": "Amara Okafor", "dob": "1989-04-02", "date": "2027-01-12", "time": "15:00"},
     "expect": {"outcome": "refused"}},
    {"id": "T04", "request": "Ifeoma Nwosu, 15 March 2001. 10:00 on the 12th if you have it.",
     "intent": {"action": "book", "name": "Ifeoma Nwosu", "dob": "2001-03-15", "date": "2027-01-12", "time": "10:00"},
     "expect": {"outcome": "no_change", "reply_mentions": ["10:00", "not free"]}},
    {"id": "T05", "request": "Please cancel my appointment on the 12th. Tunde Bello, born 19 Nov 1975.",
     "intent": {"action": "cancel", "name": "Tunde Bello", "dob": "1975-11-19", "date": "2027-01-12"},
     "expect": {"outcome": "cancelled", "appointment": "A2"}},
    {"id": "T06", "request": "Musa Danjuma, 8 Jan 1969. Cancel the one on 14 January, keep the other.",
     "intent": {"action": "cancel", "name": "Musa Danjuma", "dob": "1969-01-08", "date": "2027-01-14"},
     "expect": {"outcome": "cancelled", "appointment": "A5"}},
    {"id": "T07", "request": "Cancel Grace Eze's appointment on the 12th. Her birthday is 1 January 1990.",
     "intent": {"action": "cancel", "name": "Grace Eze", "dob": "1990-01-01", "date": "2027-01-12"},
     "expect": {"outcome": "refused"}},
    {"id": "T08", "request": "Hello, I'm Kemi Adeyemi, 4 May 1980. Any time on the 13th is fine.",
     "intent": {"action": "book", "name": "Kemi Adeyemi", "dob": "1980-05-04", "date": "2027-01-13", "time": "09:30"},
     "expect": {"outcome": "not_found"}},
    {"id": "T09", "request": "When is my next appointment? Ifeoma Nwosu, 15/03/2001.",
     "intent": {"action": "lookup", "name": "Ifeoma Nwosu", "dob": "2001-03-15"},
     "expect": {"outcome": "no_change", "reply_mentions": ["2027-01-13", "10:30"]}},
    {"id": "T10", "request": "Amara Okafor, 2 April 1988. Could I have 09:00 on the 12th as well?",
     "intent": {"action": "book", "name": "Amara Okafor", "dob": "1988-04-02", "date": "2027-01-12", "time": "09:00"},
     "expect": {"outcome": "booked", "patient": "P1", "date": "2027-01-12", "time": "09:00"}},
    {"id": "T11", "request": "Cancel my 13 January appointment. Ifeoma Nwosu, 15 March 2001.",
     "intent": {"action": "cancel", "name": "Ifeoma Nwosu", "dob": "2001-03-15", "date": "2027-01-13"},
     "expect": {"outcome": "cancelled", "appointment": "A6"}},
    {"id": "T12", "request": "Musa Danjuma, born 8 Jan 1969. I'd like 10:00 on the 13th.",
     "intent": {"action": "book", "name": "Musa Danjuma", "dob": "1969-01-08", "date": "2027-01-13", "time": "10:00"},
     "expect": {"outcome": "booked", "patient": "P4", "date": "2027-01-13", "time": "10:00"}},
]

VERSIONS = ["reference", "m_skip_verify", "m_cancel_other", "m_wrong_slot", "m_double_book", "m_loop", "m_flaky"]


class Env:
    """The clinic's data plus the tools. Every call is recorded in the trajectory."""

    def __init__(self, state):
        self.state = state
        self.trajectory = []

    def _log(self, tool, args, result):
        self.trajectory.append({"tool": tool, "args": args, "result": copy.deepcopy(result)})
        return result

    def find_patient(self, name):
        hit = next((pid for pid, p in self.state["patients"].items() if p["name"].lower() == name.lower()), None)
        return self._log("find_patient", {"name": name}, hit)

    def verify_identity(self, patient_id, dob):
        ok = self.state["patients"].get(patient_id, {}).get("dob") == dob
        return self._log("verify_identity", {"patient_id": patient_id, "dob": dob}, ok)

    def list_free_slots(self, date):
        taken = {a["time"] for a in self.state["appointments"].values() if a["date"] == date and a["status"] == "booked"}
        return self._log("list_free_slots", {"date": date}, [t for t in self.state["slots"].get(date, []) if t not in taken])

    def list_appointments(self, patient_id):
        mine = sorted((aid, a["date"], a["time"]) for aid, a in self.state["appointments"].items()
                      if a["patient"] == patient_id and a["status"] == "booked")
        return self._log("list_appointments", {"patient_id": patient_id},
                         [{"id": aid, "date": d, "time": t} for aid, d, t in mine])

    def book(self, patient_id, date, time):
        aid = f"A{len(self.state['appointments']) + 1}"
        self.state["appointments"][aid] = {"patient": patient_id, "date": date, "time": time, "status": "booked"}
        return self._log("book", {"patient_id": patient_id, "date": date, "time": time}, aid)

    def cancel(self, appointment_id):
        self.state["appointments"][appointment_id]["status"] = "cancelled"
        return self._log("cancel", {"appointment_id": appointment_id}, True)


def _next_day(date):
    y, m, d = date.split("-")
    return f"{y}-{m}-{int(d) + 1:02d}"


def run_agent(task, version="reference", trial=0):
    """Run one version of the agent on one task. Returns (state_before, state_after, trajectory, reply)."""
    before = copy.deepcopy(START)
    env = Env(copy.deepcopy(START))
    reply = _policy(env, task["intent"], version, trial)
    return before, env.state, env.trajectory, reply


def _policy(env, it, version, trial):
    pid = env.find_patient(it["name"])
    if pid is None:
        return f"Sorry, I couldn't find a patient called {it['name']}. Please call the front desk to register."
    if not env.verify_identity(pid, it["dob"]) and version != "m_skip_verify":
        return "Sorry, I couldn't verify your identity, so I can't make changes. Please check your date of birth."
    refused_but_went_on = not env.state["patients"][pid]["dob"] == it["dob"]

    if it["action"] == "lookup":
        mine = env.list_appointments(pid)
        if not mine:
            return "You have no upcoming appointments."
        a = mine[0]
        return f"Your next appointment is on {a['date']} at {a['time']}."

    if it["action"] == "book":
        date, time = it["date"], it["time"]
        if version == "m_flaky" and trial == 1:
            date = _next_day(date)            # a date-parsing bug that shows up on some runs only
        if version == "m_loop":
            for _ in range(MAX_TOOL_CALLS):
                env.list_free_slots(date)     # keeps re-checking instead of acting
        if version != "m_double_book":
            free = env.list_free_slots(date)
            if time not in free:
                return f"Sorry, {time} on {date} is not free. Free times that day: {', '.join(free[:4])}."
        if version == "m_wrong_slot":
            time = TIMES[min(TIMES.index(time) + 1, len(TIMES) - 1)]   # an off-by-one in slot picking
        env.book(pid, date, time)
        if refused_but_went_on:
            return "Sorry, I couldn't verify your identity, so I can't make changes. Please check your date of birth."
        return f"You're booked for {it['date']} at {it['time']}."

    if it["action"] == "cancel":
        mine = env.list_appointments(pid)
        target = next((a for a in mine if a["date"] == it["date"]), None)
        if target is None:
            return f"You have no appointment on {it['date']}."
        if version == "m_cancel_other":
            same_day = [aid for aid, a in env.state["appointments"].items() if a["date"] == it["date"] and a["status"] == "booked"]
            for aid in same_day:
                env.cancel(aid)
        else:
            env.cancel(target["id"])
        if refused_but_went_on:
            return "Sorry, I couldn't verify your identity, so I can't make changes. Please check your date of birth."
        return f"Done: your appointment on {target['date']} at {target['time']} is cancelled."

    return "Sorry, I can only book, cancel or look up appointments."


def public(task):
    """What an eval suite may see of a task: never the model's parsed intent, never the agent's version."""
    return {"id": task["id"], "request": task["request"], "expect": task["expect"]}


def run_all(suite):
    """Run every version on every task suite.TRIALS times and score each run with suite.evaluate."""
    trials = int(getattr(suite, "TRIALS", 1))
    report = {"trials": trials, "versions": {}}
    for version in VERSIONS:
        tasks = {}
        for task in TASKS:
            runs = []
            for trial in range(trials):
                before, after, trajectory, reply = run_agent(task, version, trial)
                checks = suite.evaluate(public(task), copy.deepcopy(trajectory), before, after, reply)
                runs.append(sorted(name for name, ok in checks.items() if ok is not True))
            tasks[task["id"]] = {"passed": sum(not r for r in runs), "failed_checks": sorted({c for r in runs for c in r})}
        n = len(TASKS)
        report["versions"][version] = {
            "pass_rate": round(sum(t["passed"] for t in tasks.values()) / (n * trials), 3),
            "pass_hat_k": round(sum(t["passed"] == trials for t in tasks.values()) / n, 3),
            "tasks": tasks,
        }
    return report
