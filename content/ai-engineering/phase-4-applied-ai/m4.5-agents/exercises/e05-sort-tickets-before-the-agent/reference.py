STOP_WORDS = {"a", "an", "the", "is", "was", "my", "i", "it", "to", "and", "of", "for", "me", "on", "in", "but", "not"}
ENDINGS = ("ing", "ed", "es", "s")


def _stem(token):
    for end in ENDINGS:
        if token.endswith(end):
            if len(token) - len(end) >= 3:
                return token[: -len(end)]
            return token
    return token


def preprocess(text, stop_words=STOP_WORDS):
    text = text.lower()
    clean = "".join(ch if ("a" <= ch <= "z" or ch.isdigit() or ch.isspace()) else " " for ch in text)
    return [_stem(t) for t in clean.split() if t not in stop_words]


def route(text, keywords, min_score=1, margin=1):
    tokens = preprocess(text)
    distinct = set(tokens)
    scores = {}
    for category, words in keywords.items():
        stems = set()
        for w in words:
            stems.update(preprocess(w))
        scores[category] = len(distinct & stems)
    ranked = sorted(scores.values(), reverse=True)
    best = ranked[0] if ranked else 0
    second = ranked[1] if len(ranked) > 1 else 0
    if best < min_score or best - second < margin:
        category = "other"
    else:
        category = next(c for c, s in scores.items() if s == best)
    return {"category": category, "scores": scores, "tokens": tokens}
