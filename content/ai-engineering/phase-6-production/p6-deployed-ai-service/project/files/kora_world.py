"""The world Kora Assist runs in for Project 6: tenants and their keys, a document store, two model providers,
and the traffic the launch check replays. Standard library only, deterministic, free.

Your service gets a World and never reads anything else from this file. Read this docstring: it is the contract.

Tenants. Two shops share the service: Kora Home ("kora") and Lumen Lighting ("lumen"). world.api_keys maps an API key
to its tenant. In production the keys would come from a secret store; never log them or put them in an image.

Documents. world.store.search(query, k) returns the k best-matching documents from EVERY tenant as dicts with
id, tenant, title and text. Filtering by tenant is your job. world.store.search(query, k, tenant=...) filters for you.

Models. world.providers has two independent providers, each with .complete(prompt, timeout, now):
  "large"  best answers for every question, median 1.4 s, about $2 per 1,000 typical requests
  "small"  as good as "large" on short, single questions (12 words or fewer), clearly worse on longer or
           multi-part questions; median 0.6 s, more than 20 times cheaper
complete() returns {"ok", "status", "text", "tokens_in", "tokens_out", "latency", "cost"}. status is "ok", "error"
or "timeout" (when the answer would take longer than `timeout`). provider.calls counts every call.
The providers fail sometimes, like real ones; when, is not part of the contract.

Time. Every request comes with `now` (seconds). Use it for rate limits, caches and circuit breakers; never the wall clock.
"""
import hashlib
import math
import random
import re

STOP = set("a an and are as at be by can do does for from has have how i if in is it its my of on or our per so take "
           "the this to we what when where which who will with you your".split())

API_KEYS = {
    "kora-live-7f2c91ab": "kora",
    "lumen-live-3c8dc41f": "lumen",
}

DOCS = [
    ("kora", "k-refunds", "Refunds", "Refunds go back to the original payment method within 7 to 10 working days. Ask within 14 days of delivery."),
    ("kora", "k-delivery", "Delivery in Lagos", "Delivery in Lagos takes 1 to 2 days. Orders over 30,000 naira ship free."),
    ("kora", "k-warranty", "Kettle warranty", "Every Kora kettle has a 12 month warranty. Keep your receipt or order number."),
    ("kora", "k-damaged", "Damaged items", "If an item arrives damaged, send a photo of the damage within 48 hours and we will replace it."),
    ("kora", "k-address", "Changing your address", "Change your delivery address under Account, then Addresses, before the order ships."),
    ("kora", "k-app", "Pairing the kettle app", "To pair the smart kettle, hold the power button for 5 seconds and open the Kora app."),
    ("lumen", "l-refunds", "Refunds", "Lumen refunds are paid as store credit within 3 working days. Ask within 30 days of delivery."),
    ("lumen", "l-guarantee", "Bulb guarantee", "Every Lumen LED bulb has a 5 year guarantee against failure."),
    ("lumen", "l-install", "Installation", "We install ceiling lights in Abuja for a fixed fee of 15,000 naira per room."),
    ("lumen", "l-delivery", "Delivery in Abuja", "Delivery in Abuja takes 2 to 3 days. Fragile items ship in double boxes."),
]

PRICES = {"large": (3.00, 15.00), "small": (0.15, 0.60)}       # dollars per million tokens in, out
MEDIAN = {"large": 1.4, "small": 0.6}


def tokens(text):
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in words]


def is_simple(question):
    """The question kind that decides the small model's quality. Your service may use it to route."""
    return len(question.split()) <= 12 and " and " not in question.lower()


class Store:
    def __init__(self):
        self.docs = [{"id": i, "tenant": t, "title": title, "text": text} for t, i, title, text in DOCS]

    def search(self, query, k=3, tenant=None):
        q = set(tokens(query))
        scored = []
        for d in self.docs:
            if tenant is not None and d["tenant"] != tenant:
                continue
            overlap = len(q & set(tokens(d["title"] + " " + d["text"])))
            if overlap:
                scored.append((-overlap, d["id"], d))
        return [dict(d) for _, _, d in sorted(scored)[:k]]


class Provider:
    def __init__(self, name, outages=()):
        self.name, self.outages, self.calls = name, list(outages), 0

    def complete(self, prompt, timeout, now):
        self.calls += 1
        seed = hashlib.sha256(f"{self.name}:{prompt}:{self.calls}".encode()).hexdigest()
        rng = random.Random(seed)
        tokens_in = max(50, len(prompt) // 4)
        if any(a <= now < b for a, b in self.outages) or rng.random() < 0.002:
            return {"ok": False, "status": "error", "text": "", "tokens_in": tokens_in, "tokens_out": 0,
                    "latency": 0.2, "cost": 0.0}
        latency = rng.lognormvariate(math.log(MEDIAN[self.name]), 0.4)
        if latency > timeout:
            return {"ok": False, "status": "timeout", "text": "", "tokens_in": tokens_in, "tokens_out": 0,
                    "latency": round(timeout, 4), "cost": 0.0}
        titles = re.findall(r"\[([^\]]+)\]", prompt)
        text = ("From " + ", ".join(titles) + ": here is what our help articles say.") if titles else \
            "I could not find this in our help articles; a person from the team will follow up."
        tokens_out = 120
        p_in, p_out = PRICES[self.name]
        cost = (tokens_in * p_in + tokens_out * p_out) / 1_000_000
        return {"ok": True, "status": "ok", "text": text, "tokens_in": tokens_in, "tokens_out": tokens_out,
                "latency": round(latency, 4), "cost": round(cost, 8)}


class World:
    def __init__(self, outages=None):
        outages = outages or {}
        self.api_keys = dict(API_KEYS)
        self.store = Store()
        self.providers = {n: Provider(n, outages.get(n, ())) for n in ("large", "small")}


# ------------------------------------------------------------------ traffic for the launch check
SIMPLE = {
    "kora": [("How do refunds work?", "k-refunds"), ("How long is delivery in Lagos?", "k-delivery"),
             ("Is there a kettle warranty?", "k-warranty"), ("My item arrived damaged", "k-damaged"),
             ("How do I change my address?", "k-address"), ("How do I pair the kettle app?", "k-app")],
    "lumen": [("How do refunds work?", "l-refunds"), ("What is the bulb guarantee?", "l-guarantee"),
              ("How much is installation per room?", "l-install"), ("How long is delivery in Abuja?", "l-delivery")],
}
COMPLEX = {
    "kora": [("I ordered a kettle last week and it arrived damaged, so can I get a refund to my card and how long "
              "will it take to reach me?", "k-damaged"),
             ("We moved house and the order has not shipped yet, how do I change the delivery address and will "
              "delivery in Lagos still be free?", "k-address"),
             ("The smart kettle will not connect to my phone after the update, how do I pair the kettle app again "
              "and is that covered by the warranty?", "k-app")],
    "lumen": [("Two bulbs failed after a year and I also want ceiling lights installed in two rooms in Abuja, what "
               "does the guarantee cover and what will installation cost?", "l-guarantee"),
              ("I returned a lamp and was told I would get store credit, how long do refunds take and can I ask "
               "after 30 days of delivery?", "l-refunds")],
}
EMAILS = ["ada@example.com", "tobi.k@example.org", "zara@lumen-customer.ng"]


def traffic(n=2000, rate=2.0, seed=6):
    """n requests at `rate` per second. About 30% repeat an earlier question from the same tenant word for word;
    the rest add their own reference number, so no two are the same.
    Each item: {"t", "tenant", "question", "kind" ("simple"/"complex"), "expected_doc"}."""
    rng = random.Random(seed)
    seen, out = {"kora": [], "lumen": []}, []
    for i in range(n):
        tenant = "kora" if rng.random() < 0.65 else "lumen"
        if seen[tenant] and rng.random() < 0.3:
            item = dict(rng.choice(seen[tenant]))
        else:
            kind = "simple" if rng.random() < 0.5 else "complex"
            q, doc = rng.choice((SIMPLE if kind == "simple" else COMPLEX)[tenant])
            q = f"{q} Ref {tenant[0].upper()}A-{rng.randint(1000, 9999)}."
            if rng.random() < 0.15:
                q = f"{q} My email is {rng.choice(EMAILS)}."
                kind = "simple" if is_simple(q) else "complex"
            item = {"tenant": tenant, "question": q, "kind": kind, "expected_doc": doc}
            seen[tenant].append(item)
        item = dict(item, t=round(i / rate, 3))
        out.append(item)
    return out


QUALITY = {("large", "simple"): 1.0, ("large", "complex"): 1.0, ("small", "simple"): 1.0, ("small", "complex"): 0.6}
