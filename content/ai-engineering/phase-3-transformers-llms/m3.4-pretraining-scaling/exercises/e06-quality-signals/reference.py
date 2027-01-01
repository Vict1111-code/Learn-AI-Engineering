import re
from collections import Counter


def words(text):
    return re.findall(r"\w+", text.lower())


def stopword_share(text, stopwords):
    ws = words(text)
    if not ws:
        return 0.0
    return sum(1 for w in ws if w in stopwords) / len(ws)


def duplicate_line_share(text):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        return 0.0
    seen, repeats = set(), 0
    for ln in lines:
        if ln in seen:
            repeats += 1
        seen.add(ln)
    return repeats / len(lines)


def top_bigram_share(text):
    ws = words(text)
    pairs = list(zip(ws, ws[1:]))
    if not pairs:
        return 0.0
    return Counter(pairs).most_common(1)[0][1] / len(pairs)


def check(text, stopwords, min_words=50, min_stopwords=0.05, max_duplicate_lines=0.3, max_top_bigram=0.2):
    reasons = []
    if len(words(text)) < min_words:
        reasons.append("too short")
    if stopword_share(text, stopwords) < min_stopwords:
        reasons.append("too few stop words")
    if duplicate_line_share(text) > max_duplicate_lines:
        reasons.append("repeated lines")
    if top_bigram_share(text) > max_top_bigram:
        reasons.append("repeated phrase")
    return not reasons, reasons
