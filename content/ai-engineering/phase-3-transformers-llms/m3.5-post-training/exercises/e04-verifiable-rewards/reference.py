import math
import re
from fractions import Fraction


def _boxes(text):
    """All complete \\boxed{...} contents, and whether one was left open."""
    found, i = [], 0
    while (i := text.find("\\boxed{", i)) != -1:
        depth, j = 1, i + 7
        while j < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        if depth:
            return found, True
        found.append(text[i + 7:j - 1])
        i = j
    return found, False


def extract_answer(text):
    found, open_ = _boxes(text)
    if open_ or not found or not found[-1].strip():
        return None
    return found[-1].strip()


def to_number(s):
    s = s.strip().replace(",", "").replace("$", "").replace(" ", "")
    m = re.fullmatch(r"\\frac\{(-?\d+)\}\{(\d+)\}", s)
    if m:
        s = f"{m[1]}/{m[2]}"
    if not re.fullmatch(r"-?(\d+(\.\d+)?|\.\d+)(/\d+)?", s):
        return None
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None


def correct(text, truth):
    answer = extract_answer(text)
    if answer is None:
        return False
    a, b = to_number(answer), to_number(str(truth))
    if a is not None and b is not None:
        return a == b
    return answer.replace(" ", "").lower() == str(truth).replace(" ", "").lower()


def well_formed(text):
    if text.count("<think>") != 1 or text.count("</think>") != 1:
        return False
    start, end = text.index("<think>"), text.index("</think>")
    if end < start or "\\boxed" in text[start:end]:
        return False
    found, open_ = _boxes(text[end:])
    return not open_ and len(found) == 1 and text.count("\\boxed") == 1


def reward(text, truth):
    if not well_formed(text):
        return 0.0
    return 1.0 if correct(text, truth) else 0.1


def group_advantages(rewards, eps=1e-6):
    r = [float(x) for x in rewards]
    mean = sum(r) / len(r)
    std = math.sqrt(sum((x - mean) ** 2 for x in r) / len(r))
    return [(x - mean) / (std + eps) for x in r]


def pass_at_k(n, c, k):
    if n - c < k:
        return 1.0
    return 1 - math.comb(n - c, k) / math.comb(n, k)
