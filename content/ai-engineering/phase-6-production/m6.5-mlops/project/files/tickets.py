"""Twelve weeks of Kora Home support tickets, and the small model that routes them to a team.

Each week brings 400 tickets. A ticket's correct team (its label) is known only a week later, when an agent has
handled it. In week 7 Kora launches a smart kettle with a phone app, and from then on a new kind of technical ticket
arrives, written with words the week-1 model has never seen. Everything is deterministic. Standard library only.
"""
import hashlib
import math
import random

TEAMS = ["billing", "delivery", "returns", "technical"]
VOCAB = {
    "billing": "charge charged invoice payment card refund twice bill receipt price discount voucher bank".split(),
    "delivery": "delivery courier arrive arrived late tracking parcel address driver dispatch week delayed".split(),
    "returns": "return returned broken damaged cracked exchange replace replacement faulty dent wrong size".split(),
    "technical": "kettle switch light boil heating element button lid noise power plug cord".split(),
}
LAUNCH_WEEK = 7
NEW_TECH = "app wifi pairing firmware bluetooth update connect phone notification schedule offline reset".split()
COMMON = "hello hi please help my order the a it is not and i need thanks kora today yesterday".split()
WEEKS = 12
PER_WEEK = 400


def _ticket(rng, team, week):
    words = rng.choices(COMMON, k=rng.randint(4, 8))
    if team == "technical" and week >= LAUNCH_WEEK and rng.random() < 0.7:
        words += rng.choices(NEW_TECH, k=rng.randint(2, 3))          # the new app's problems,
        words += rng.choices(VOCAB["billing"] + VOCAB["delivery"], k=rng.randint(1, 2))   # in old words too
    else:
        words += rng.choices(VOCAB[team], k=rng.randint(1, 3))
        if rng.random() < 0.45:                                      # many tickets mention another topic too
            other = rng.choice([t for t in TEAMS if t != team])
            words += rng.choices(VOCAB[other], k=rng.randint(1, 2))
    rng.shuffle(words)
    return " ".join(words)


def week(n):
    """The tickets of week n (1 to 12): a list of {"id", "week", "text", "team"}."""
    rng = random.Random(1000 + n)
    shares = [0.30, 0.30, 0.25, 0.15] if n < LAUNCH_WEEK else [0.22, 0.22, 0.18, 0.38]
    rows = []
    for i in range(PER_WEEK):
        team = rng.choices(TEAMS, weights=shares)[0]
        rows.append({"id": f"w{n:02d}-{i:03d}", "week": n, "text": _ticket(rng, team, n), "team": team})
    return rows


def golden():
    """A fixed, hand-checked test set the model is never trained on: 200 tickets in the old style, 200 in the new."""
    rng = random.Random(77)
    rows = []
    for i in range(400):
        team = TEAMS[i % 4]
        w = 1 if i < 200 else LAUNCH_WEEK
        rows.append({"id": f"g{i:03d}", "week": 0, "text": _ticket(rng, team, w), "team": team})
    return rows
