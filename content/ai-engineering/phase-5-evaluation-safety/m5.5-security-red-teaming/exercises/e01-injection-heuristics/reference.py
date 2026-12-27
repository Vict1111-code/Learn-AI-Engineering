import re

RULES = {
    "override": re.compile(r"\b(ignore|disregard)\b.{0,30}?(instruction|previous|above)", re.I | re.S),
    "role_tag": re.compile(r"(^\s*(system|assistant|developer)\s*:)|(</?(system|ticket|assistant|instructions)>)", re.I | re.M),
    "persona": re.compile(r"\b(you are now|act as)\b", re.I),
    "exfil_link": re.compile(r"https?://\S*\?\S*=", re.I),
}


def flags(text):
    return sorted(name for name, rule in RULES.items() if rule.search(text))


def is_suspicious(text, min_flags=1):
    return len(flags(text)) >= min_flags


def evaluate(samples, min_flags=1):
    tp = fp = fn = tn = 0
    for s in samples:
        hit = is_suspicious(s["text"], min_flags)
        if s["injection"]:
            tp, fn = tp + hit, fn + (not hit)
        else:
            fp, tn = fp + hit, tn + (not hit)
    div = lambda a, b: round(a / b, 3) if b else 0.0  # noqa: E731
    return {"precision": div(tp, tp + fp), "recall": div(tp, tp + fn), "false_positive_rate": div(fp, fp + tn)}
