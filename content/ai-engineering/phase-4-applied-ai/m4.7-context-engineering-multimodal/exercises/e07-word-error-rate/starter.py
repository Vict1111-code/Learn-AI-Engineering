def words(text):
    return text.lower().split()


def align(reference, hypothesis):
    raise NotImplementedError


def wer(reference, hypothesis):
    # Counts positions that differ, which is wrong as soon as a word is missing or added.
    r, h = words(reference), words(hypothesis)
    diff = sum(1 for a, b in zip(r, h) if a != b) + abs(len(r) - len(h))
    return round(diff / len(r), 3) if r else 0.0


def keyword_misses(reference, hypothesis, keywords):
    return []
