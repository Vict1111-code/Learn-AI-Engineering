import math
import re
from collections import Counter


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def lcs_len(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b, start=1):
            cur.append(prev[j - 1] + 1 if x == y else max(prev[j], cur[j - 1]))
        prev = cur
    return prev[-1]


def rouge_l(output, reference):
    o, r = tokens(output), tokens(reference)
    m = lcs_len(o, r)
    if m == 0:
        return 0.0
    p, rec = m / len(o), m / len(r)
    return round(2 * p * rec / (p + rec), 4)


def bleu1(output, reference):
    o, r = tokens(output), tokens(reference)
    if not o:
        return 0.0
    ref = Counter(r)
    clipped = sum(min(c, ref[w]) for w, c in Counter(o).items())
    bp = 1.0 if len(o) >= len(r) else math.exp(1 - len(r) / len(o))
    return round(bp * clipped / len(o), 4)


def disagreements(cases, high=0.7, low=0.3):
    out = {"high_but_wrong": [], "low_but_right": []}
    for c in cases:
        s = rouge_l(c["output"], c["reference"])
        if s >= high and not c["correct"]:
            out["high_but_wrong"].append(c["id"])
        elif s < low and c["correct"]:
            out["low_but_right"].append(c["id"])
    return out
