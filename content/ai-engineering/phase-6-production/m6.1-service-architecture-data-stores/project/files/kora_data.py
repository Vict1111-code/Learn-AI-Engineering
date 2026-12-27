"""Shared pieces for the Kora Assist API project: tenants, API keys, seed documents, a toy embedding and a toy model.

Two shops run on the same service: Kora Home (tenant "kora") and Lumen Lighting (tenant "lumen"). Each has its own
help articles, users and conversations, and must never see the other's.

embed(text) and fake_model(question, sources) stand in for an embedding model and a chat model, so the project
runs offline, for free and the same way every time. Swap them for real calls later; nothing else changes.
"""
import hashlib
import math
import re

DIM = 256
STOP = set("a an and are as at be by can do does for from has have how i if in is it its my of on or our per so take the this to we what when where which who will with you your".split())

# API key -> who is calling. Admins may add documents.
API_KEYS = {
    "kora-ada-7f2c": {"tenant": "kora", "user": "ada", "admin": False},
    "kora-tobi-91ab": {"tenant": "kora", "user": "tobi", "admin": False},
    "kora-admin-55e0": {"tenant": "kora", "user": "kora-admin", "admin": True},
    "lumen-zara-3c8d": {"tenant": "lumen", "user": "zara", "admin": False},
    "lumen-admin-c41f": {"tenant": "lumen", "user": "lumen-admin", "admin": True},
}

SEED_DOCS = {
    "kora": [
        ("Refunds", "Refunds go back to the original payment method within 7 to 10 working days. Ask within 14 days of delivery."),
        ("Delivery in Lagos", "Delivery in Lagos takes 1 to 2 days. Orders over 30,000 naira ship free."),
        ("Kettle warranty", "Every Kora kettle has a 12 month warranty. Keep your receipt or order number."),
        ("Damaged items", "If an item arrives damaged, send a photo of the damage within 48 hours and we will replace it."),
        ("Changing your address", "Change your delivery address under Account, then Addresses, before the order ships."),
    ],
    "lumen": [
        ("Refunds", "Lumen refunds are paid as store credit within 3 working days. Ask within 30 days of delivery."),
        ("Bulb guarantee", "Every Lumen LED bulb has a 5 year guarantee against failure."),
        ("Installation", "We install ceiling lights in Abuja for a fixed fee of 15,000 naira per room."),
        ("Delivery in Abuja", "Delivery in Abuja takes 2 to 3 days. Fragile items ship in double boxes."),
    ],
}


def tokens(text):
    """Lower-case words without common filler words, with a plural "s" removed (refunds -> refund)."""
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in words]


def embed(text):
    """A deterministic 256-number 'embedding': hashed bag of words, scaled to length 1."""
    v = [0.0] * DIM
    for t in tokens(text):
        h = int(hashlib.md5(t.encode()).hexdigest(), 16)
        v[h % DIM] += 1.0
    norm = math.sqrt(sum(x * x for x in v)) or 1.0
    return [round(x / norm, 6) for x in v]


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b))


def fake_model(question, sources):
    """Answer from the given sources (a list of {"id", "title", "body"}), or say it does not know."""
    if not sources:
        return "I don't know. Please contact our support team."
    top = sources[0]
    first = top["body"].split(". ")[0].rstrip(".")
    return f"From '{top['title']}': {first}."
