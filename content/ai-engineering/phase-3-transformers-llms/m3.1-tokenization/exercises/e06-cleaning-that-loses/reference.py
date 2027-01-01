import string
import unicodedata

_PUNCT = set(string.punctuation)


def strip_punctuation(text):
    return "".join(c for c in text if c not in _PUNCT)


def strip_marks(text):
    apart = unicodedata.normalize("NFD", text)
    kept = "".join(c for c in apart if unicodedata.combining(c) == 0)
    return unicodedata.normalize("NFC", kept)


def classic_clean(text, stopwords):
    words = strip_marks(strip_punctuation(text.lower())).split()
    return [w for w in words if w not in stopwords]


def collisions(words, clean):
    groups = {}
    for w in words:
        groups.setdefault(clean(w), set()).add(w)
    return {form: sorted(originals) for form, originals in groups.items() if len(originals) >= 2}


def broken_round_trips(texts, encode, decode):
    return [i for i, t in enumerate(texts) if decode(encode(t)) != t]
