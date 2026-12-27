"""Six hours of Kora Assist traffic against two model providers that sometimes fail.

Standard library only. Deterministic: the same policy always gets the same results.

Requests arrive twice a second (43,200 in all). Each must be answered within DEADLINE seconds.
Your policy answers a request by calling providers through `call(provider, timeout)`:

  "primary"   the main model: best answers (quality 1.0), median 1.2 s, about 0.3% errors normally
  "fallback"  a smaller model from another provider: quality 0.9, median 0.9 s, about 0.5% errors
  "cache"     a stored answer for common questions (req["faq"] is True for about 20% of requests):
              quality 0.85, 0.02 s; returns status "miss" for other requests

A call returns {"ok", "status", "latency", "time"}: status is "ok", "error" (5xx), "timeout", "rate_limited" (429)
or "miss"; latency is how long the call took (at most `timeout`); time is when it ended.
The primary allows at most PRIMARY_RATE calls in any one second; beyond that it answers 429.

INCIDENTS lists what goes wrong with the primary during the run. Your policy does not get to see it.
"""
import math
import random

DURATION = 6 * 3600
RATE = 2                       # requests per second
DEADLINE = 8.0                 # seconds a user will wait
PRIMARY_RATE = 5               # calls per second before 429
QUALITY = {"primary": 1.0, "fallback": 0.9, "cache": 0.85}
INCIDENTS = [
    {"name": "outage", "label": "full outage", "start": 3600, "end": 4200},     # every call fails fast
    {"name": "slow", "label": "slowdown", "start": 9000, "end": 9600},          # answers take ~15 s
    {"name": "blip", "label": "one-minute blip", "start": 14000, "end": 14060},  # 30% of calls fail
]


def requests():
    rng = random.Random(66)
    for i in range(DURATION * RATE):
        yield {"id": i, "t": i / RATE, "faq": rng.random() < 0.2, "text": f"question {i}"}


def _incident(t):
    for inc in INCIDENTS:
        if inc["start"] <= t < inc["end"]:
            return inc["name"]
    return None


class Providers:
    def __init__(self):
        self.calls = []                       # (start, provider, status)
        self._recent_primary = []             # start times of recent primary calls

    def call(self, req, attempt, provider, start, timeout):
        rng = random.Random(f"{provider}:{req['id']}:{attempt}")
        timeout = max(0.0, float(timeout))
        if provider == "cache":
            status, took = ("ok", 0.02) if req["faq"] else ("miss", 0.01)
        elif provider == "primary":
            self._recent_primary = [s for s in self._recent_primary if s > start - 1.0]
            self._recent_primary.append(start)
            inc = _incident(start)
            if len(self._recent_primary) > PRIMARY_RATE:
                status, took = "rate_limited", 0.05
            elif inc == "outage":
                status, took = "error", 0.1
            elif inc == "blip" and rng.random() < 0.3:
                status, took = "error", 0.3
            elif rng.random() < 0.003:
                status, took = "error", 0.2
            else:
                median = 15.0 if inc == "slow" else 1.2
                status, took = "ok", rng.lognormvariate(math.log(median), 0.45)
        elif provider == "fallback":
            if rng.random() < 0.005:
                status, took = "error", 0.2
            else:
                status, took = "ok", rng.lognormvariate(math.log(0.9), 0.4)
        else:
            raise ValueError(f"unknown provider {provider!r}")
        if took > timeout:
            status, took = "timeout", timeout
        self.calls.append((start, provider, status))
        return {"ok": status == "ok", "status": status, "latency": round(took, 4), "time": round(start + took, 4)}


def run(policy):
    """Send every request through policy.handle(req, now, call). Returns one record per request."""
    providers = Providers()
    records = []
    for req in requests():
        state = {"elapsed": 0.0, "attempt": 0, "answer": None}

        def call(provider, timeout, req=req, state=state):
            result = providers.call(req, state["attempt"], provider, req["t"] + state["elapsed"], timeout)
            state["attempt"] += 1
            state["elapsed"] += result["latency"]
            if result["ok"] and state["answer"] is None:
                state["answer"] = provider
            return result

        policy.handle(req, req["t"], call)
        ok = state["answer"] is not None and state["elapsed"] <= DEADLINE
        records.append({"id": req["id"], "t": req["t"], "answered_by": state["answer"] if ok else None,
                        "latency": round(state["elapsed"], 4), "calls": state["attempt"]})
    return records, providers.calls
