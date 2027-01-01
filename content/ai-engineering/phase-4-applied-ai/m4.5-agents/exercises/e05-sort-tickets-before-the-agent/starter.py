STOP_WORDS = {"a", "an", "the", "is", "was", "my", "i", "it", "to", "and", "of", "for", "me", "on", "in", "but", "not"}


def preprocess(text, stop_words=STOP_WORDS):
    # Only lowercases and splits for now: punctuation, stop words and stemming are missing.
    return text.lower().split()


def route(text, keywords, min_score=1, margin=1):
    raise NotImplementedError
