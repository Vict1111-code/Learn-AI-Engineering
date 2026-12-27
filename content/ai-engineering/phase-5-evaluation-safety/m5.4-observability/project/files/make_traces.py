"""Write a week of production traces from Kora Home's support assistant to traces.jsonl.

    python make_traces.py

One JSON object per line, one line per span. Every trace has one root span (kind "request") and child spans for
model calls ("llm"), tool calls ("tool") and retrieval ("retrieval"). Times are milliseconds since the Unix epoch, UTC.

Somewhere in this week, three things went wrong. Finding them is your job. The data is seeded, so everyone gets
the same file.
"""
import json
import random
from datetime import datetime, timedelta, timezone

SEED = 2027
START = datetime(2027, 1, 4, tzinfo=timezone.utc)
DAYS = 7
PRICE_IN, PRICE_OUT = 1.0 / 1e6, 5.0 / 1e6        # dollars per token for model-small

V7_FROM = datetime(2027, 1, 6, 14, tzinfo=timezone.utc)       # incident A starts
LOOKUP_BAD_FROM = datetime(2027, 1, 8, 3, tzinfo=timezone.utc)  # incident B starts
NEW_INDEX_FROM = datetime(2027, 1, 9, 12, tzinfo=timezone.utc)  # incident C starts

FIRST = ["Ada", "Chidi", "Bisi", "Femi", "Ngozi", "Yusuf", "Kemi", "Tobi", "Zainab", "Emeka"]
LAST = ["Obi", "Okoro", "Adeyemi", "Bello", "Eze", "Lawal", "Nwosu", "Ibrahim"]


def ms(t):
    return int(t.timestamp() * 1000)


def contact(rng):
    first, last = rng.choice(FIRST), rng.choice(LAST)
    style = rng.random()
    if style < 0.35:
        return f"My email is {first.lower()}.{last.lower()}@example.com"
    if style < 0.6:
        return f"call me on +234 80{rng.randint(1, 9)} {rng.randint(100, 999)} {rng.randint(1000, 9999)}"
    if style < 0.8:
        return f"my number is 080{rng.randint(10000000, 99999999)}"
    return f"reach me at {first.lower()}{rng.randint(1, 99)}@mail.example.org or 0703-{rng.randint(100, 999)}-{rng.randint(1000, 9999)}"


def message(rng, route, order):
    base = {
        "refund": [f"I want a refund for order {order}, the kettle arrived broken.",
                   f"Order {order} was charged twice, please refund one.",
                   f"Can I get my money back for {order}? It never came."],
        "delivery": [f"Where is my order {order}?", f"Order {order} says delivered but I don't have it.",
                     f"When will {order} arrive?"],
        "faq": ["Do you deliver to Port Harcourt?", "How long is the warranty on blenders?",
                "Can I change my delivery address after ordering?", "Do you take bank transfers?"],
    }[route]
    text = rng.choice(base)
    if rng.random() < 0.3:
        text += " " + contact(rng) + "."
    return text


class Trace:
    def __init__(self, trace_id):
        self.trace_id, self.spans, self.n = trace_id, [], 0

    def span(self, name, kind, start, end, parent, attrs):
        self.n += 1
        sid = f"{self.trace_id}-s{self.n}"
        self.spans.append({"trace_id": self.trace_id, "span_id": sid, "parent_id": parent, "name": name, "kind": kind,
                           "start_ms": ms(start), "end_ms": ms(end), "attrs": attrs})
        return sid


def llm(tr, rng, t, root, step):
    tin, tout = rng.randint(900, 1600), rng.randint(80, 260)
    dur = timedelta(milliseconds=rng.randint(600, 1400) + tout * 6)
    tr.span(f"llm.step{step}", "llm", t, t + dur, root,
            {"model": "model-small", "input_tokens": tin, "output_tokens": tout,
             "cost_usd": round(tin * PRICE_IN + tout * PRICE_OUT, 6)})
    return t + dur


def build(rng, n, t0):
    tr = Trace(f"t{n:05d}")
    route = rng.choices(["refund", "delivery", "faq"], [0.35, 0.35, 0.3])[0]
    order = f"K-{rng.randint(10000, 99999)}"
    version = "v7" if route == "refund" and t0 >= V7_FROM else "v6"
    root_attrs = {"route": route, "prompt_version": version, "user_message": message(rng, route, order)}
    spans_before = len(tr.spans)
    root = tr.span("request", "request", t0, t0, None, root_attrs)
    t, status, empty = t0 + timedelta(milliseconds=rng.randint(20, 60)), "ok", False

    if route in ("refund", "delivery"):
        bad = t0 >= LOOKUP_BAD_FROM and rng.random() < 0.3
        dur = timedelta(milliseconds=10000 if bad else rng.randint(80, 400))
        tool_status = "timeout" if bad else ("error" if rng.random() < 0.01 else "ok")
        tr.span("tool.order_lookup", "tool", t, t + dur, root, {"tool": "order_lookup", "status": tool_status})
        t += dur
        if tool_status != "ok":
            status = "error"
    else:
        index = "kb-2027-01" if t0 >= NEW_INDEX_FROM else "kb-2026-12"
        empty = index == "kb-2027-01" and rng.random() < 0.4
        n_results = 0 if empty else rng.randint(3, 5)
        dur = timedelta(milliseconds=rng.randint(60, 250))
        tr.span("retrieval.kb", "retrieval", t, t + dur, root, {"index": index, "n_results": n_results})
        t += dur

    if status == "ok":
        steps = rng.randint(3, 5) if version == "v7" else rng.randint(1, 2)
        for step in range(1, steps + 1):
            t = llm(tr, rng, t, root, step)
        if route == "refund" and rng.random() < 0.5:
            dur = timedelta(milliseconds=rng.randint(100, 300))
            tr.span("tool.create_refund", "tool", t, t + dur, root, {"tool": "create_refund", "status": "ok"})
            t += dur
        reply = f"Thanks, I've looked into {order} for you." if route != "faq" else "Here is what our policy says."
        if "@" in root_attrs["user_message"] and rng.random() < 0.5:
            email = next(w for w in root_attrs["user_message"].split() if "@" in w).rstrip(".")
            reply += f" I'll also send the details to {email}."
    else:
        reply = "Sorry, I can't reach our order system right now. Please try again shortly."

    p_down = 0.5 if empty else (0.3 if status == "error" else 0.05)
    feedback = None
    if rng.random() < 0.4:
        feedback = "down" if rng.random() < p_down else "up"
    t += timedelta(milliseconds=rng.randint(10, 40))
    root_span = tr.spans[spans_before]
    root_span["end_ms"] = ms(t)
    root_span["attrs"].update({"status": status, "reply": reply, "feedback": feedback})
    return tr.spans


def generate():
    rng = random.Random(SEED)
    spans, n = [], 0
    for hour in range(DAYS * 24):
        base = START + timedelta(hours=hour)
        for _ in range(rng.randint(9, 15)):
            n += 1
            spans.extend(build(rng, n, base + timedelta(seconds=rng.randint(0, 3599))))
    spans.sort(key=lambda s: (s["start_ms"], s["span_id"]))
    return spans


def hidden_truth():
    """For graders and obs_check.py: the three incidents, when they started and what they hit."""
    return [
        {"name": "refund prompt v7 loops", "signal": "cost_per_trace", "cause": {"prompt_version": "v7"},
         "start": V7_FROM.strftime("%Y-%m-%dT%H:00")},
        {"name": "order lookup timeouts", "signal": "error_rate", "cause": {"tool": "order_lookup"},
         "start": LOOKUP_BAD_FROM.strftime("%Y-%m-%dT%H:00")},
        {"name": "new index returns nothing", "signal": "thumbs_down_rate", "cause": {"index": "kb-2027-01"},
         "start": NEW_INDEX_FROM.strftime("%Y-%m-%dT%H:00")},
    ]


if __name__ == "__main__":
    spans = generate()
    with open("traces.jsonl", "w") as f:
        for s in spans:
            f.write(json.dumps(s) + "\n")
    print(f"wrote {len(spans)} spans in {len({s['trace_id'] for s in spans})} traces to traces.jsonl")
