import math
import re
import string

_PUNCT = set(string.punctuation) - {"."}


def normalise(text):
    text = text.lower().replace(",", "")
    text = "".join(ch for ch in text if ch not in _PUNCT)
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    text = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", text)
    return " ".join(text.split())


def exact(output, reference):
    return normalise(output) == normalise(reference)


def token_f1(output, reference):
    out, ref = normalise(output).split(), normalise(reference).split()
    if not out or not ref:
        return 0.0
    common = sum(min(out.count(w), ref.count(w)) for w in set(out))
    if common == 0:
        return 0.0
    p, r = common / len(out), common / len(ref)
    return round(2 * p * r / (p + r), 3)


def numbers(text):
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?", normalise(text))]


def numbers_match(output, reference, rel_tol=0.0):
    out, ref = numbers(output), numbers(reference)

    def has(values, x):
        return any(math.isclose(x, v, rel_tol=rel_tol) for v in values)

    return all(has(out, x) for x in ref) and all(has(ref, x) for x in out)


def failed_checks(answer, checks):
    return sorted(name for name, check in checks.items() if not check(answer))
